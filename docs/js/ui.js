import { drawQRCode } from './qrcode-lite.js';

export function setupUI(property, deps) {
  const { webglOk } = deps;

  const landing = document.getElementById('landing-overlay');
  const appShell = document.getElementById('app-shell');
  const galleryView = document.getElementById('gallery-view');
  const sidePanel = document.getElementById('side-panel');

  document.getElementById('prop-title').textContent = property.title;
  document.getElementById('prop-subtitle').textContent = property.subtitle;
  document.getElementById('landing-desc').textContent = property.summary;

  // Populate Feature List
  const featUl = document.getElementById('feature-list');
  property.features.forEach((f) => {
    const li = document.createElement('li');
    if (f.status === 'estimated') li.classList.add('estimated');
    li.innerHTML = `<strong>${f.label}：</strong>${f.value}`;
    featUl.appendChild(li);
  });

  const btnTogglePanel = document.getElementById('btn-toggle-panel');
  const btnClosePanel = document.getElementById('btn-close-panel');
  const isMobileViewport = () => window.innerWidth <= 820;

  function setPanelOpen(open) {
    sidePanel.classList.toggle('open', open);
    if (btnTogglePanel) {
      btnTogglePanel.classList.toggle('active', open);
      btnTogglePanel.textContent = open ? '收合面板' : '控制面板';
    }
  }

  function autoCollapseOnMobile() {
    if (isMobileViewport()) setPanelOpen(false);
  }

  // Populate Floor Buttons
  const floorBox = document.getElementById('floor-buttons');
  property.floors.forEach((fl, idx) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'btn' + (idx === 0 ? ' active' : '');
    btn.textContent = fl.label;
    btn.addEventListener('click', () => {
      floorBox.querySelectorAll('.btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      if (deps.floorMgr) deps.floorMgr.applyFloorPreset(fl);
      autoCollapseOnMobile();
    });
    floorBox.appendChild(btn);
  });

  // Display Mode Buttons
  document.querySelectorAll('[data-mode]').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('[data-mode]').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      if (deps.floorMgr) deps.floorMgr.setDisplayMode(btn.dataset.mode, property.model.defaultCamera);
      autoCollapseOnMobile();
    });
  });

  // Furniture & Hotspots Toggles
  let furnOn = true;
  const btnFurn = document.getElementById('btn-toggle-furniture');
  btnFurn.addEventListener('click', () => {
    furnOn = !furnOn;
    btnFurn.classList.toggle('active', furnOn);
    btnFurn.textContent = `家具顯示：${furnOn ? '開' : '關'}`;
    if (deps.floorMgr) deps.floorMgr.setFurnitureVisible(furnOn);
  });

  let hsOn = true;
  const btnHs = document.getElementById('btn-toggle-hotspots');
  btnHs.addEventListener('click', () => {
    hsOn = !hsOn;
    btnHs.classList.toggle('active', hsOn);
    btnHs.textContent = `空間標籤：${hsOn ? '開' : '關'}`;
    if (deps.hotspotMgr) deps.hotspotMgr.setVisible(hsOn);
  });

  // Camera Reset & Auto Rotate
  document.getElementById('btn-reset-cam').addEventListener('click', () => {
    if (deps.camCtrl) {
      deps.camCtrl.flyTo(property.model.defaultCamera.position, property.model.defaultCamera.target, 800);
    }
  });
  let autoRot = false;
  const btnRot = document.getElementById('btn-auto-rotate');
  btnRot.addEventListener('click', () => {
    autoRot = !autoRot;
    btnRot.classList.toggle('active', autoRot);
    if (deps.camCtrl) deps.camCtrl.setAutoRotate(autoRot);
  });

  // Tour controls
  const btnTourStart = document.getElementById('btn-tour-start');
  const btnTourPause = document.getElementById('btn-tour-pause');
  const btnTourStop = document.getElementById('btn-tour-stop');
  btnTourStart.addEventListener('click', () => { deps.tourMgr && deps.tourMgr.start(); autoCollapseOnMobile(); });
  btnTourPause.addEventListener('click', () => deps.tourMgr && deps.tourMgr.togglePause());
  btnTourStop.addEventListener('click', () => deps.tourMgr && deps.tourMgr.stop());

  // Lighting Time-of-Day
  document.querySelectorAll('[data-time]').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('[data-time]').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      if (deps.lightingMgr) deps.lightingMgr.setTimeOfDay(btn.dataset.time);
      autoCollapseOnMobile();
    });
  });

  // Mobile panel drawer toggle & close
  btnTogglePanel.addEventListener('click', () => {
    setPanelOpen(!sidePanel.classList.contains('open'));
  });
  if (btnClosePanel) {
    btnClosePanel.addEventListener('click', () => setPanelOpen(false));
  }
  document.getElementById('viewport-3d').addEventListener('pointerdown', () => {
    if (isMobileViewport() && sidePanel.classList.contains('open')) {
      setPanelOpen(false);
    }
  });

  // Hotspot Info Drawer
  const drawer = document.getElementById('info-drawer');
  document.getElementById('btn-close-drawer').addEventListener('click', () => {
    drawer.classList.add('hidden');
  });

  function openHotspotDrawer(hs) {
    document.getElementById('drawer-img').src = hs.image;
    document.getElementById('drawer-img').alt = hs.title;
    document.getElementById('drawer-title').textContent = hs.title;
    const tag = document.getElementById('drawer-status');
    tag.textContent = hs.status === 'estimated' ? '推估項目' : '實景確認';
    tag.className = 'tag-status' + (hs.status === 'estimated' ? ' estimated' : '');
    document.getElementById('drawer-desc').textContent = hs.description;
    drawer.classList.remove('hidden');
    if (deps.camCtrl && hs.camera) {
      deps.camCtrl.flyTo(hs.camera.position, hs.camera.target, 900);
    }
  }

  // Static Renders Gallery
  let galIdx = 0;
  let useLabeled = true;
  let zoom = 1.0;
  const galImg = document.getElementById('gallery-main-img');
  const galTitle = document.getElementById('gallery-title');
  const galDl = document.getElementById('btn-download-img');
  const galThumbs = document.getElementById('gallery-thumbs');
  const btnToggleLabel = document.getElementById('btn-toggle-label-ver');

  function renderGalleryImage() {
    const item = property.images[galIdx];
    const src = useLabeled ? item.labeled : item.clean;
    galImg.src = src;
    galTitle.textContent = item.title;
    galDl.href = src;
    galDl.download = `${item.id}-${useLabeled ? 'labeled' : 'clean'}.jpg`;
    galImg.style.transform = `scale(${zoom})`;
    galThumbs.querySelectorAll('.thumb-btn').forEach((b, i) => b.classList.toggle('active', i === galIdx));
  }

  property.images.forEach((im, idx) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'thumb-btn' + (idx === 0 ? ' active' : '');
    b.innerHTML = `<img src="${im.labeled}" alt="${im.title}" /><span>${im.id}</span>`;
    b.addEventListener('click', () => {
      galIdx = idx;
      zoom = 1.0;
      renderGalleryImage();
    });
    galThumbs.appendChild(b);
  });

  btnToggleLabel.addEventListener('click', () => {
    useLabeled = !useLabeled;
    btnToggleLabel.textContent = useLabeled ? '切換無文字乾淨版' : '切換中文標示版';
    renderGalleryImage();
  });
  document.getElementById('btn-zoom-in').addEventListener('click', () => {
    zoom = Math.min(2.6, zoom + 0.3);
    galImg.style.transform = `scale(${zoom})`;
  });
  document.getElementById('btn-zoom-out').addEventListener('click', () => {
    zoom = Math.max(0.6, zoom - 0.3);
    galImg.style.transform = `scale(${zoom})`;
  });
  document.getElementById('btn-zoom-reset').addEventListener('click', () => {
    zoom = 1.0;
    galImg.style.transform = 'scale(1)';
  });

  // Entry & View Switching
  function show3D() {
    if (!webglOk) {
      alert('目前瀏覽器不支援 WebGL，系統將自動為您開啟擬真靜態配置圖模式。');
      showGallery();
      return;
    }
    landing.classList.add('hidden');
    galleryView.classList.add('hidden');
    appShell.classList.remove('hidden');
    requestAnimationFrame(() => window.dispatchEvent(new Event('resize')));
  }

  function showGallery() {
    landing.classList.add('hidden');
    galleryView.classList.remove('hidden');
    renderGalleryImage();
  }

  document.getElementById('btn-enter-3d').addEventListener('click', show3D);
  document.getElementById('btn-enter-gallery').addEventListener('click', showGallery);
  document.getElementById('btn-open-gallery').addEventListener('click', showGallery);
  document.getElementById('btn-back-3d').addEventListener('click', show3D);

  // Fullscreen
  document.getElementById('btn-fullscreen').addEventListener('click', () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen?.();
    } else {
      document.exitFullscreen?.();
    }
  });

  // Share & QR Code Modal
  const shareModal = document.getElementById('share-modal');
  document.getElementById('btn-share').addEventListener('click', () => {
    const url = window.location.href;
    document.getElementById('share-url-preview').textContent = url;
    drawQRCode(document.getElementById('qr-canvas'), url, 190);
    shareModal.classList.remove('hidden');
  });
  document.getElementById('btn-close-share').addEventListener('click', () => shareModal.classList.add('hidden'));
  document.getElementById('btn-copy-url').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      alert('已複製展示網址！');
    } catch {
      alert('請手動複製上方網址。');
    }
  });
  document.getElementById('btn-share-line').addEventListener('click', () => {
    const u = encodeURIComponent(window.location.href);
    window.open(`https://social-plugins.line.me/lineit/share?url=${u}`, '_blank', 'noopener');
  });
  document.getElementById('btn-native-share').addEventListener('click', async () => {
    if (navigator.share) {
      try {
        await navigator.share({ title: property.title, text: property.subtitle, url: window.location.href });
      } catch { /* user cancelled */ }
    } else {
      alert('目前瀏覽器不支援原生分享，請使用複製網址或 QR Code。');
    }
  });

  return { openHotspotDrawer, showGallery };
}
