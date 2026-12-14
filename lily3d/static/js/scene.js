import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { SMAAPass } from "three/addons/postprocessing/SMAAPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";

const DEFAULT_CAMERA = {
  position: [0.2, 0.72, 7.6],
  target: [0.0, -0.2, 0.0],
};

function windowEnvironment() {
  const env = new THREE.Scene();
  env.background = new THREE.Color(0x161310);

  const room = new THREE.Mesh(
    new THREE.BoxGeometry(14, 9, 14),
    new THREE.MeshStandardMaterial({ color: 0x2b2622, side: THREE.BackSide, roughness: 1 })
  );
  env.add(room);

  const windowLight = new THREE.Mesh(
    new THREE.PlaneGeometry(4.6, 5.8),
    new THREE.MeshBasicMaterial({ color: 0xfff3e2 })
  );
  windowLight.position.set(-4.1, 1.6, 2.4);
  windowLight.lookAt(0, 0.3, 0);
  env.add(windowLight);

  const bounce = new THREE.Mesh(
    new THREE.PlaneGeometry(7, 4),
    new THREE.MeshBasicMaterial({ color: 0x6a7860 })
  );
  bounce.rotation.x = -Math.PI / 2;
  bounce.position.y = -2.4;
  env.add(bounce);

  const warmFill = new THREE.Mesh(
    new THREE.PlaneGeometry(3.2, 2.4),
    new THREE.MeshBasicMaterial({ color: 0xc9a48a })
  );
  warmFill.position.set(3.4, 0.8, -2.6);
  warmFill.lookAt(0, 0.2, 0);
  env.add(warmFill);
  return env;
}

const ScanShader = {
  uniforms: {
    tDiffuse: { value: null },
    time: { value: 0 },
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform sampler2D tDiffuse;
    uniform float time;
    varying vec2 vUv;
    void main() {
      vec4 color = texture2D(tDiffuse, vUv);
      float fine = smoothstep(0.92, 1.0, fract(vUv.y * 280.0));
      float band = smoothstep(0.985, 1.0, fract(vUv.y * 22.0 + time * 0.03));
      float lum = dot(color.rgb, vec3(0.32, 0.5, 0.18));
      float streak = fine * 0.045 + band * 0.13;
      color.rgb += streak * (0.1 + lum * 0.6) * vec3(0.78, 0.84, 1.0);
      gl_FragColor = color;
    }
  `,
};

function contactTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 256;
  const ctx = canvas.getContext("2d");
  const gradient = ctx.createRadialGradient(128, 128, 6, 128, 128, 122);
  gradient.addColorStop(0, "rgba(0, 0, 0, 0.34)");
  gradient.addColorStop(0.42, "rgba(0, 0, 0, 0.1)");
  gradient.addColorStop(1, "rgba(0, 0, 0, 0)");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 256, 256);
  return new THREE.CanvasTexture(canvas);
}

export function createScene(canvas) {
  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: false,
    preserveDrawingBuffer: true,
  });
  const pixelRatio = Math.min(window.devicePixelRatio || 1, 1.5);
  renderer.setPixelRatio(pixelRatio);
  renderer.setClearColor(0x020204, 1);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.96;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0x020204, 0.01);

  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(windowEnvironment(), 0.06).texture;
  scene.environmentIntensity = 0.85;

  const camera = new THREE.PerspectiveCamera(38, 1, 0.05, 50);
  camera.position.set(...DEFAULT_CAMERA.position);

  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = 0.06;
  controls.target.set(...DEFAULT_CAMERA.target);
  controls.minDistance = 2.2;
  controls.maxDistance = 14;
  controls.update();

  const hemi = new THREE.HemisphereLight(0xffd6ef, 0x10140e, 0.28);
  const key = new THREE.DirectionalLight(0xfff4ea, 2.05);
  key.position.set(2.6, 4.6, 3.2);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.near = 0.6;
  key.shadow.camera.far = 18;
  key.shadow.camera.left = -3.6;
  key.shadow.camera.right = 3.6;
  key.shadow.camera.top = 4.2;
  key.shadow.camera.bottom = -4.2;
  key.shadow.bias = -0.0007;
  key.shadow.normalBias = 0.03;
  key.shadow.radius = 6;
  const rim = new THREE.DirectionalLight(0xff8ad4, 0.9);
  rim.position.set(-3.2, 1.6, -2.4);
  const fill = new THREE.DirectionalLight(0xb7c7a8, 0.38);
  fill.position.set(-1.4, 0.6, 2.8);
  scene.add(hemi, key, rim, fill);

  const shadowCatcher = new THREE.Mesh(
    new THREE.CircleGeometry(2.4, 64),
    new THREE.ShadowMaterial({ color: 0x000000, opacity: 0.32 })
  );
  shadowCatcher.rotation.x = -Math.PI / 2;
  shadowCatcher.position.y = -2.5;
  shadowCatcher.receiveShadow = true;
  scene.add(shadowCatcher);

  const contact = new THREE.Mesh(
    new THREE.CircleGeometry(1.05, 48),
    new THREE.MeshBasicMaterial({
      map: contactTexture(),
      transparent: true,
      opacity: 0.7,
      depthWrite: false,
    })
  );
  contact.rotation.x = -Math.PI / 2;
  contact.position.y = -2.485;
  scene.add(contact);

  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), 0.28, 0.46, 0.72);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const smaa = new SMAAPass(1, 1);
  composer.addPass(smaa);
  const scan = new ShaderPass(ScanShader);
  composer.addPass(scan);

  function resize() {
    const width = canvas.clientWidth || canvas.parentElement.clientWidth;
    const height = canvas.clientHeight || canvas.parentElement.clientHeight;
    renderer.setSize(width, height, false);
    composer.setSize(width, height);
    bloom.setSize(width, height);
    smaa.setSize(width * pixelRatio, height * pixelRatio);
    camera.aspect = width / Math.max(height, 1);
    camera.updateProjectionMatrix();
  }

  function applyCamera(frame) {
    const position = frame?.position || DEFAULT_CAMERA.position;
    const target = frame?.target || DEFAULT_CAMERA.target;
    camera.position.set(...position);
    controls.target.set(...target);
    controls.maxDistance = frame?.max_distance || 14;
    controls.update();
  }

  function render(time = 0) {
    scan.uniforms.time.value = time;
    composer.render();
  }

  resize();
  return { renderer, scene, camera, controls, resize, applyCamera, render };
}
