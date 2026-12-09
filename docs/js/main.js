import { isWebGLAvailable, createSceneContext } from './scene.js';
import { loadPropertyGLB } from './model-loader.js';
import { createCameraController } from './controls.js';
import { createFloorManager } from './floor-manager.js';
import { createHotspotManager } from './hotspots.js';
import { createTourManager } from './tour.js';
import { createLightingManager } from './lighting.js';
import { setupUI } from './ui.js?v=20261209';

async function bootstrap() {
  const resp = await fetch('./properties/farmhouse-001/property.json');
  const property = await resp.json();

  const webglOk = isWebGLAvailable();
  const deps = { webglOk };

  let ctx = null;
  let camCtrl = null;
  let floorMgr = null;
  let hotspotMgr = null;
  let lightingMgr = null;
  let tourMgr = null;

  const loaderEl = document.getElementById('loader-overlay');
  const progressFill = document.getElementById('progress-fill');
  const progressText = document.getElementById('progress-text');

  if (webglOk) {
    ctx = createSceneContext(document.getElementById('viewport-3d'));
    camCtrl = createCameraController(ctx.camera, ctx.renderer.domElement);
    lightingMgr = createLightingManager(ctx.scene, ctx.isMobile);
    camCtrl.flyTo(property.model.defaultCamera.position, property.model.defaultCamera.target, 100);
    deps.camCtrl = camCtrl;
    deps.lightingMgr = lightingMgr;
  }

  const ui = setupUI(property, deps);

  if (!webglOk) {
    loaderEl.classList.add('hidden');
    return;
  }

  try {
    const modelRoot = await loadPropertyGLB(property.model.glbUrl, (pct) => {
      progressFill.style.width = `${pct}%`;
      progressText.textContent = `${pct}%`;
    });
    ctx.scene.add(modelRoot);

    floorMgr = createFloorManager(modelRoot, camCtrl);
    hotspotMgr = createHotspotManager(
      ctx.scene,
      ctx.camera,
      document.getElementById('label-layer'),
      property.hotspots,
      (hs) => ui.openHotspotDrawer(hs)
    );

    const btnStart = document.getElementById('btn-tour-start');
    const btnPause = document.getElementById('btn-tour-pause');
    const btnStop = document.getElementById('btn-tour-stop');
    const tourStatus = document.getElementById('tour-status');

    tourMgr = createTourManager(property.tourStops, camCtrl, floorMgr, (msg, st) => {
      tourStatus.textContent = msg;
      btnStart.disabled = st.running;
      btnPause.disabled = !st.running;
      btnStop.disabled = !st.running;
      btnPause.textContent = st.paused ? '繼續導覽' : '暫停導覽';
    });

    deps.floorMgr = floorMgr;
    deps.hotspotMgr = hotspotMgr;
    deps.tourMgr = tourMgr;
    // Re-bind late-loaded managers onto existing UI deps reference
    Object.assign(deps, { floorMgr, hotspotMgr, tourMgr });

    loaderEl.classList.add('hidden');

    const animate = (now) => {
      requestAnimationFrame(animate);
      camCtrl.update(now);
      floorMgr.updateExplode();
      ctx.renderer.render(ctx.scene, ctx.camera);
      hotspotMgr.render();
    };
    requestAnimationFrame(animate);
  } catch (err) {
    console.error('Failed to load GLB:', err);
    progressText.textContent = '3D 模型載入失敗，將切換至靜態配置圖模式。';
    setTimeout(() => {
      loaderEl.classList.add('hidden');
      ui.showGallery();
    }, 1200);
  }
}

bootstrap();
