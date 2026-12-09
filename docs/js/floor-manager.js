const NODE_NAMES = [
  'SITE', 'GARDEN', 'FLOOR_01', 'FLOOR_02', 'FLOOR_03', 'ROOF', 'ANNEX', 'BATH_POOL',
  'ANNEX_ROOF', 'F1_EXTERIOR_WALLS', 'F2_EXTERIOR_WALLS',
  'F1_FURNITURE', 'F2_FURNITURE', 'F3_FURNITURE', 'ANNEX_FURNITURE'
];

export function createFloorManager(modelRoot, camCtrl) {
  const nodes = {};
  for (const n of NODE_NAMES) {
    const found = modelRoot.getObjectByName(n);
    if (found) nodes[n] = found;
  }

  const state = {
    mode: 'full',
    furnitureVisible: true,
    explodeProgress: 0,
    explodeTarget: 0,
  };

  function setNodeVisible(name, vis) {
    if (nodes[name]) nodes[name].visible = vis;
  }

  function resetAllVisible() {
    for (const k of Object.keys(nodes)) {
      nodes[k].visible = true;
    }
    applyFurnitureFlag();
  }

  function applyFurnitureFlag() {
    for (const fn of ['F1_FURNITURE', 'F2_FURNITURE', 'F3_FURNITURE', 'ANNEX_FURNITURE']) {
      setNodeVisible(fn, state.furnitureVisible);
    }
  }

  function applyFloorPreset(preset) {
    state.explodeTarget = 0;
    resetAllVisible();
    if (preset.hide) {
      preset.hide.forEach((h) => setNodeVisible(h, false));
    }
    if (preset.camera) {
      camCtrl.flyTo(preset.camera.position, preset.camera.target, 950);
    }
  }

  function setDisplayMode(mode, defaultCam) {
    state.mode = mode;
    state.explodeTarget = mode === 'exploded' ? 1 : 0;
    resetAllVisible();

    if (mode === 'cutaway') {
      setNodeVisible('ROOF', false);
      setNodeVisible('ANNEX_ROOF', false);
      setNodeVisible('F2_EXTERIOR_WALLS', false);
      setNodeVisible('F1_EXTERIOR_WALLS', false);
    } else if (mode === 'no-roof') {
      setNodeVisible('ROOF', false);
      setNodeVisible('ANNEX_ROOF', false);
    } else if (mode === 'no-ext') {
      setNodeVisible('F1_EXTERIOR_WALLS', false);
      setNodeVisible('F2_EXTERIOR_WALLS', false);
    } else if (mode === 'top') {
      setNodeVisible('ROOF', false);
      setNodeVisible('ANNEX_ROOF', false);
      camCtrl.flyTo([0.1, 38, 0.1], [0, 2, -2], 900);
    } else if (mode === 'exploded') {
      camCtrl.flyTo([20, 18, 22], [0, 5, -3], 900);
    } else if (mode === 'full' && defaultCam) {
      camCtrl.flyTo(defaultCam.position, defaultCam.target, 900);
    }
  }

  function setFurnitureVisible(vis) {
    state.furnitureVisible = vis;
    applyFurnitureFlag();
  }

  function updateExplode() {
    if (Math.abs(state.explodeTarget - state.explodeProgress) < 0.002) {
      state.explodeProgress = state.explodeTarget;
    } else {
      state.explodeProgress += (state.explodeTarget - state.explodeProgress) * 0.1;
    }
    const p = state.explodeProgress;
    if (nodes.FLOOR_02) nodes.FLOOR_02.position.y = 4.2 * p;
    if (nodes.FLOOR_03) nodes.FLOOR_03.position.y = 8.4 * p;
    if (nodes.ROOF) nodes.ROOF.position.y = 11.6 * p;
    if (nodes.ANNEX_ROOF) nodes.ANNEX_ROOF.position.y = 3.5 * p;
  }

  return { applyFloorPreset, setDisplayMode, setFurnitureVisible, updateExplode, setNodeVisible };
}
