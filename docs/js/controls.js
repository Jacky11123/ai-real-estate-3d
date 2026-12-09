import * as THREE from 'three';
import { OrbitControls } from '../vendor/three/controls/OrbitControls.js';

export function createCameraController(camera, domElement) {
  const controls = new OrbitControls(camera, domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.07;
  controls.maxPolarAngle = Math.PI * 0.485;
  controls.minDistance = 4;
  controls.maxDistance = 85;
  controls.autoRotate = false;
  controls.autoRotateSpeed = 0.7;

  let anim = null;

  function flyTo(posArr, targetArr, durationMs = 900) {
    const startPos = camera.position.clone();
    const startTgt = controls.target.clone();
    const endPos = new THREE.Vector3(...posArr);
    const endTgt = new THREE.Vector3(...targetArr);
    const t0 = performance.now();
    anim = { startPos, startTgt, endPos, endTgt, t0, durationMs };
  }

  function update(now) {
    if (anim) {
      const elapsed = now - anim.t0;
      const t = Math.min(1, elapsed / anim.durationMs);
      const ease = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
      camera.position.lerpVectors(anim.startPos, anim.endPos, ease);
      controls.target.lerpVectors(anim.startTgt, anim.endTgt, ease);
      if (t >= 1) anim = null;
    }
    controls.update();
  }

  function setAutoRotate(enabled) {
    controls.autoRotate = enabled;
  }

  return { controls, flyTo, update, setAutoRotate };
}
