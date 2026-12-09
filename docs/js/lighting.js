import * as THREE from 'three';

export function createLightingManager(scene, isMobile) {
  const hemi = new THREE.HemisphereLight(0xf6f9ff, 0x8d8270, 0.95);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xfff5e4, 2.2);
  sun.position.set(18, 28, 20);
  sun.castShadow = true;
  const sSize = isMobile ? 1024 : 2048;
  sun.shadow.mapSize.set(sSize, sSize);
  sun.shadow.camera.near = 2;
  sun.shadow.camera.far = 90;
  sun.shadow.camera.left = -28;
  sun.shadow.camera.right = 28;
  sun.shadow.camera.top = 28;
  sun.shadow.camera.bottom = -28;
  sun.shadow.bias = -0.0005;
  scene.add(sun);

  const interiorLights = [];
  const pts = [
    [3.2, 2.5, -4.5],
    [4.0, 2.5, -9.0],
    [3.2, 5.6, -3.0],
    [-4.6, 2.2, 7.5],
    [0.0, 3.0, -15.5],
    [4.2, 2.0, -18.2],
  ];
  for (const [x, y, z] of pts) {
    const pl = new THREE.PointLight(0xffcf87, 0, 14, 1.5);
    pl.position.set(x, y, z);
    scene.add(pl);
    interiorLights.push(pl);
  }

  function setTimeOfDay(mode) {
    if (mode === 'day') {
      scene.background.setHex(0xdbe8f4);
      scene.fog.color.setHex(0xdbe8f4);
      hemi.intensity = 0.95;
      hemi.color.setHex(0xf6f9ff);
      sun.intensity = 2.2;
      sun.color.setHex(0xfff5e4);
      sun.position.set(18, 28, 20);
      interiorLights.forEach((l) => (l.intensity = 0.2));
    } else if (mode === 'dusk') {
      scene.background.setHex(0xe8a87c);
      scene.fog.color.setHex(0xd89b72);
      hemi.intensity = 0.65;
      hemi.color.setHex(0xffc99e);
      sun.intensity = 1.4;
      sun.color.setHex(0xff9452);
      sun.position.set(-24, 9, 14);
      interiorLights.forEach((l) => (l.intensity = 2.2));
    } else if (mode === 'night') {
      scene.background.setHex(0x162032);
      scene.fog.color.setHex(0x162032);
      hemi.intensity = 0.25;
      hemi.color.setHex(0x4b6584);
      sun.intensity = 0.25;
      sun.color.setHex(0x8aa8d8);
      sun.position.set(-14, 22, -12);
      interiorLights.forEach((l) => (l.intensity = 4.5));
    }
  }

  setTimeOfDay('day');
  return { setTimeOfDay };
}
