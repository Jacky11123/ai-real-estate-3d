import * as THREE from 'three';
import { CSS2DRenderer, CSS2DObject } from '../vendor/three/renderers/CSS2DRenderer.js';

export function createHotspotManager(scene, camera, labelContainer, hotspotsData, onSelect) {
  const labelRenderer = new CSS2DRenderer();
  labelRenderer.setSize(window.innerWidth, window.innerHeight);
  labelRenderer.domElement.style.position = 'fixed';
  labelRenderer.domElement.style.top = '0';
  labelRenderer.domElement.style.left = '0';
  labelRenderer.domElement.style.pointerEvents = 'none';
  labelContainer.appendChild(labelRenderer.domElement);

  const pins = [];
  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();

  hotspotsData.forEach((hs) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'hotspot-pin' + (hs.status === 'estimated' ? ' estimated' : '');
    btn.textContent = hs.title;
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      onSelect(hs);
    });

    const obj = new CSS2DObject(btn);
    obj.position.set(...hs.position);
    scene.add(obj);
    pins.push({ obj, data: hs });
  });

  // Also support 3D mesh raycasting for interactive feedback
  const markerGeo = new THREE.SphereGeometry(0.22, 12, 12);
  const markerMat = new THREE.MeshBasicMaterial({ color: 0xd9a86c, transparent: true, opacity: 0.75 });
  const markerMeshes = hotspotsData.map((hs) => {
    const m = new THREE.Mesh(markerGeo, markerMat);
    m.position.set(...hs.position);
    m.userData.hotspot = hs;
    scene.add(m);
    return m;
  });

  const onPointerClick = (ev) => {
    pointer.x = (ev.clientX / window.innerWidth) * 2 - 1;
    pointer.y = -(ev.clientY / window.innerHeight) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);
    const hits = raycaster.intersectObjects(markerMeshes, false);
    if (hits.length > 0 && hits[0].object.userData.hotspot) {
      onSelect(hits[0].object.userData.hotspot);
    }
  };
  window.addEventListener('click', onPointerClick);

  const onResize = () => {
    labelRenderer.setSize(window.innerWidth, window.innerHeight);
  };
  window.addEventListener('resize', onResize);

  function setVisible(vis) {
    pins.forEach(({ obj }) => { obj.visible = vis; });
    markerMeshes.forEach((m) => { m.visible = vis; });
    labelContainer.style.display = vis ? 'block' : 'none';
  }

  function render() {
    labelRenderer.render(scene, camera);
  }

  return { setVisible, render };
}
