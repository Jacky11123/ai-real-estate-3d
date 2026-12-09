import { GLTFLoader } from '../vendor/three/loaders/GLTFLoader.js';

export function loadPropertyGLB(url, onProgress) {
  return new Promise((resolve, reject) => {
    const loader = new GLTFLoader();
    loader.load(
      url,
      (gltf) => {
        const root = gltf.scene;
        root.traverse((obj) => {
          if (obj.isMesh) {
            obj.castShadow = true;
            obj.receiveShadow = true;
          }
        });
        resolve(root);
      },
      (xhr) => {
        if (onProgress && xhr.total > 0) {
          onProgress(Math.min(100, Math.round((xhr.loaded / xhr.total) * 100)));
        }
      },
      (err) => reject(err)
    );
  });
}
