/* Lightweight pure-JS QR Code Canvas renderer (Byte mode, Version 2-6, ECC Level L) */
const EXP = new Uint8Array(512);
const LOG = new Uint8Array(256);
(() => {
  let x = 1;
  for (let i = 0; i < 255; i++) {
    EXP[i] = x;
    LOG[x] = i;
    x <<= 1;
    if (x & 0x100) x ^= 0x11d;
  }
  for (let i = 255; i < 512; i++) EXP[i] = EXP[i - 255];
})();

function gfMul(a, b) {
  return a === 0 || b === 0 ? 0 : EXP[LOG[a] + LOG[b]];
}

function rsPoly(ecLen) {
  let poly = [1];
  for (let i = 0; i < ecLen; i++) {
    const next = new Array(poly.length + 1).fill(0);
    for (let j = 0; j < poly.length; j++) {
      next[j] ^= poly[j];
      next[j + 1] ^= gfMul(poly[j], EXP[i]);
    }
    poly = next;
  }
  return poly;
}

function rsEncode(data, ecLen) {
  const gen = rsPoly(ecLen);
  const res = new Uint8Array(data.length + ecLen);
  res.set(data);
  for (let i = 0; i < data.length; i++) {
    const coef = res[i];
    if (coef !== 0) {
      for (let j = 0; j < gen.length; j++) res[i + j] ^= gfMul(gen[j], coef);
    }
  }
  return res.slice(data.length);
}

// Capacity table (Version 1..6, ECC L, single block where possible)
const VERSIONS = [
  { v: 2, size: 25, total: 44, data: 34, ec: 10, align: [6, 18] },
  { v: 3, size: 29, total: 70, data: 55, ec: 15, align: [6, 22] },
  { v: 4, size: 33, total: 100, data: 80, ec: 20, align: [6, 26] },
  { v: 5, size: 37, total: 134, data: 108, ec: 26, align: [6, 30] },
  { v: 6, size: 41, total: 172, data: 136, ec: 36, align: [6, 34] },
];

export function drawQRCode(canvas, text, pxSize = 200) {
  const bytes = new TextEncoder().encode(text);
  const spec = VERSIONS.find((s) => bytes.length + 3 <= s.data) || VERSIONS[VERSIONS.length - 1];
  const n = spec.size;
  const maxBytes = Math.min(bytes.length, spec.data - 3);

  const bits = [];
  const pushBits = (val, len) => {
    for (let i = len - 1; i >= 0; i--) bits.push((val >> i) & 1);
  };
  pushBits(0b0100, 4); // Byte mode
  pushBits(maxBytes, 8);
  for (let i = 0; i < maxBytes; i++) pushBits(bytes[i], 8);
  pushBits(0, Math.min(4, spec.data * 8 - bits.length));
  while (bits.length % 8 !== 0) bits.push(0);
  const dataCW = new Uint8Array(spec.data);
  for (let i = 0; i < bits.length / 8; i++) {
    let b = 0;
    for (let j = 0; j < 8; j++) b = (b << 1) | bits[i * 8 + j];
    dataCW[i] = b;
  }
  const pad = [0xec, 0x11];
  for (let i = bits.length / 8, p = 0; i < spec.data; i++, p++) dataCW[i] = pad[p & 1];

  const ecCW = rsEncode(dataCW, spec.ec);
  const fullCW = new Uint8Array(spec.total);
  fullCW.set(dataCW);
  fullCW.set(ecCW, spec.data);

  const mat = Array.from({ length: n }, () => new Int8Array(n).fill(-1));
  const reserved = Array.from({ length: n }, () => new Uint8Array(n));

  const placeFinder = (r0, c0) => {
    for (let r = -1; r <= 7; r++) {
      for (let c = -1; c <= 7; c++) {
        const rr = r0 + r, cc = c0 + c;
        if (rr < 0 || rr >= n || cc < 0 || cc >= n) continue;
        const on = (r >= 0 && r <= 6 && c >= 0 && c <= 6) &&
          (r === 0 || r === 6 || c === 0 || c === 6 || (r >= 2 && r <= 4 && c >= 2 && c <= 4));
        mat[rr][cc] = on ? 1 : 0;
        reserved[rr][cc] = 1;
      }
    }
  };
  placeFinder(0, 0);
  placeFinder(0, n - 7);
  placeFinder(n - 7, 0);

  // Alignment pattern
  const ac = spec.align[1];
  for (let r = -2; r <= 2; r++) {
    for (let c = -2; c <= 2; c++) {
      const on = Math.abs(r) === 2 || Math.abs(c) === 2 || (r === 0 && c === 0);
      mat[ac + r][ac + c] = on ? 1 : 0;
      reserved[ac + r][ac + c] = 1;
    }
  }

  for (let i = 8; i < n - 8; i++) {
    mat[6][i] = i % 2 === 0 ? 1 : 0;
    mat[i][6] = i % 2 === 0 ? 1 : 0;
    reserved[6][i] = 1;
    reserved[i][6] = 1;
  }
  mat[n - 8][8] = 1;
  reserved[n - 8][8] = 1;

  // Reserve format info
  for (let i = 0; i < 9; i++) {
    if (i !== 6) {
      reserved[8][i] = 1;
      reserved[i][8] = 1;
    }
  }
  for (let i = 0; i < 8; i++) {
    reserved[8][n - 1 - i] = 1;
    reserved[n - 1 - i][8] = 1;
  }

  // Place data bits (mask 0: (r + c) % 2 === 0)
  let bitIdx = 0;
  let up = true;
  for (let col = n - 1; col > 0; col -= 2) {
    if (col === 6) col--;
    for (let i = 0; i < n; i++) {
      const r = up ? n - 1 - i : i;
      for (let dc = 0; dc < 2; dc++) {
        const c = col - dc;
        if (reserved[r][c]) continue;
        const cwIdx = bitIdx >> 3;
        const bit = cwIdx < fullCW.length ? (fullCW[cwIdx] >> (7 - (bitIdx & 7))) & 1 : 0;
        mat[r][c] = bit ^ ((r + c) % 2 === 0 ? 1 : 0);
        bitIdx++;
      }
    }
    up = !up;
  }

  // Format info for ECC L (01) + Mask 0 (000) -> 0b111011111000100
  const fmt = 0b111011111000100;
  for (let i = 0; i < 6; i++) {
    const b = (fmt >> (14 - i)) & 1;
    mat[8][i] = b;
    mat[n - 1 - i][8] = b;
  }
  mat[8][7] = (fmt >> 8) & 1;
  mat[n - 7][8] = (fmt >> 8) & 1;
  mat[8][8] = (fmt >> 7) & 1;
  mat[7][8] = (fmt >> 6) & 1;
  for (let i = 0; i < 6; i++) {
    const b = (fmt >> (5 - i)) & 1;
    mat[8][n - 6 + i] = b;
    mat[5 - i][8] = b;
  }

  canvas.width = pxSize;
  canvas.height = pxSize;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, pxSize, pxSize);
  const quiet = 2;
  const cell = pxSize / (n + quiet * 2);
  ctx.fillStyle = "#22201c";
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      if (mat[r][c] === 1) {
        ctx.fillRect(Math.floor((c + quiet) * cell), Math.floor((r + quiet) * cell), Math.ceil(cell), Math.ceil(cell));
      }
    }
  }
}
