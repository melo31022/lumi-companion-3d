import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { VRMLoaderPlugin, VRMUtils } from "three-vrm";

const canvas = document.getElementById("avatar-canvas");
const loading = document.getElementById("loading");
const errorBox = document.getElementById("error");
const label = document.getElementById("model-label");

const scene = new THREE.Scene();
scene.background = new THREE.Color("#1b1728");
scene.fog = new THREE.Fog("#1b1728", 7, 18);

const camera = new THREE.PerspectiveCamera(34, 1, 0.1, 80);
camera.position.set(0, 1.35, 5.7);
camera.lookAt(0, 1.16, 0);

// Keep GPU use predictable on integrated graphics and low-memory laptops.
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: false,
  alpha: false,
  powerPreference: "low-power"
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.15));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;

scene.add(new THREE.HemisphereLight(0xded5ff, 0x42324b, 2.0));
const keyLight = new THREE.DirectionalLight(0xffe7f4, 2.6);
keyLight.position.set(-3, 5, 5);
scene.add(keyLight);
const rimLight = new THREE.DirectionalLight(0x9584ff, 1.8);
rimLight.position.set(3, 2, -3);
scene.add(rimLight);

const floor = new THREE.Mesh(
  new THREE.CircleGeometry(2.2, 48),
  new THREE.MeshStandardMaterial({ color: "#252035", roughness: 1 })
);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -0.06;
scene.add(floor);

let avatar = null;
let vrm = null;
let talking = false;
let emotion = "neutral";
let blinkTimer = 0;
let blinkValue = 0;
let lastFrameTime = 0;
const FRAME_INTERVAL = 1000 / 30;
let proceduralParts = null;

function material(color, roughness = 0.85) {
  return new THREE.MeshStandardMaterial({ color, roughness });
}

function makeEllipsoid(parent, name, color, position, scale) {
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 18), material(color));
  mesh.name = name;
  mesh.position.set(...position);
  mesh.scale.set(...scale);
  parent.add(mesh);
  return mesh;
}

function createPrototype() {
  const root = new THREE.Group();
  root.name = "LumiProceduralPrototype";

  makeEllipsoid(root, "hair-back", "#30213f", [0, 1.35, -0.16], [0.72, 0.93, 0.48]);
  makeEllipsoid(root, "torso", "#7660c7", [0, 0.35, 0], [0.78, 0.83, 0.43]);
  makeEllipsoid(root, "collar", "#f4e8ff", [0, 0.98, 0.12], [0.34, 0.19, 0.2]);
  makeEllipsoid(root, "neck", "#e9b7a9", [0, 1.18, 0.05], [0.19, 0.31, 0.2]);
  makeEllipsoid(root, "head", "#f2c6b8", [0, 1.78, 0.06], [0.58, 0.66, 0.48]);
  makeEllipsoid(root, "hair-cap", "#33264d", [0, 2.08, 0.00], [0.62, 0.43, 0.52]);
  makeEllipsoid(root, "bang-left", "#3b2b56", [-0.27, 1.99, 0.39], [0.22, 0.34, 0.14]);
  makeEllipsoid(root, "bang-right", "#3b2b56", [0.08, 2.02, 0.43], [0.20, 0.34, 0.13]);
  makeEllipsoid(root, "side-hair-left", "#30213f", [-0.52, 1.52, 0.04], [0.16, 0.54, 0.19]);
  makeEllipsoid(root, "side-hair-right", "#30213f", [0.52, 1.52, 0.04], [0.16, 0.54, 0.19]);

  const eyes = [];
  for (const x of [-0.205, 0.205]) {
    makeEllipsoid(root, "eye-white", "#fff7f4", [x, 1.79, 0.51], [0.105, 0.125, 0.045]);
    const eye = makeEllipsoid(root, "eye", "#5540a0", [x, 1.79, 0.552], [0.055, 0.083, 0.026]);
    makeEllipsoid(root, "eye-shine", "#ffffff", [x - 0.018, 1.824, 0.578], [0.018, 0.025, 0.012]);
    eyes.push(eye);
  }
  const mouth = makeEllipsoid(root, "mouth", "#a94f70", [0, 1.53, 0.526], [0.065, 0.018, 0.018]);

  const armLeft = makeEllipsoid(root, "arm-left", "#806bd0", [-0.82, 0.32, 0.00], [0.20, 0.58, 0.22]);
  const armRight = makeEllipsoid(root, "arm-right", "#806bd0", [0.82, 0.32, 0.00], [0.20, 0.58, 0.22]);
  makeEllipsoid(root, "hand-left", "#f2c6b8", [-0.86, -0.20, 0.02], [0.13, 0.15, 0.14]);
  makeEllipsoid(root, "hand-right", "#f2c6b8", [0.86, -0.20, 0.02], [0.13, 0.15, 0.14]);
  makeEllipsoid(root, "hair-pin", "#e8c7ff", [-0.43, 2.20, 0.30], [0.10, 0.07, 0.05]);
  proceduralParts = {
    eyes, mouth, armLeft, armRight,
    head: root.children.find((item) => item.name === "head")
  };
  return root;
}

function applyProceduralEmotion(value) {
  if (!proceduralParts) return;
  const { mouth, head } = proceduralParts;
  const shapes = {
    neutral: [0.018, 0.065, 0],
    happy: [0.035, 0.085, -0.02],
    sad: [0.012, 0.055, 0.025],
    angry: [0.012, 0.07, 0],
    surprised: [0.055, 0.045, 0],
    thinking: [0.014, 0.045, 0.01]
  };
  const values = shapes[value] || shapes.neutral;
  mouth.scale.y = values[0] / 0.018;
  mouth.scale.x = values[1] / 0.065;
  head.rotation.z = values[2];
}

function createAvatar() {
  avatar = createPrototype();
  scene.add(avatar);
  label.textContent = "LUMI · PROCEDURAL TEST AVATAR";
  applyProceduralEmotion(emotion);
}

async function loadVRM(url) {
  try {
    const loader = new GLTFLoader();
    loader.register((parser) => new VRMLoaderPlugin(parser));
    const gltf = await loader.loadAsync(url);
    const newVrm = gltf.userData.vrm;
    if (!newVrm) throw new Error("O arquivo não contém um personagem VRM válido.");

    VRMUtils.removeUnnecessaryVertices(gltf.scene);
    VRMUtils.removeUnnecessaryJoints(gltf.scene);
    if (avatar) scene.remove(avatar);
    if (vrm) VRMUtils.deepDispose(vrm.scene);

    vrm = newVrm;
    avatar = vrm.scene;
    avatar.position.set(0, -0.05, 0);
    avatar.rotation.y = Math.PI;
    scene.add(avatar);
    proceduralParts = null;
    label.textContent = "LUMI · CUSTOM VRM";
    setEmotion(emotion);
    return true;
  } catch (error) {
    console.error("VRM load failed:", error);
    errorBox.hidden = false;
    errorBox.textContent = "Não foi possível carregar o VRM. A personagem de teste continua ativa.";
    return false;
  }
}

function setEmotion(value) {
  const allowed = ["neutral", "happy", "sad", "angry", "surprised", "thinking"];
  emotion = allowed.includes(value) ? value : "neutral";
  if (vrm && vrm.expressionManager) {
    for (const name of ["happy", "sad", "angry", "surprised", "relaxed"]) {
      try { vrm.expressionManager.setValue(name, 0); } catch (_) {}
    }
    const map = { happy: "happy", sad: "sad", angry: "angry", surprised: "surprised", thinking: "relaxed" };
    if (map[emotion]) {
      try { vrm.expressionManager.setValue(map[emotion], 0.85); } catch (_) {}
    }
  } else {
    applyProceduralEmotion(emotion);
  }
}

function setTalking(value) {
  talking = Boolean(value);
}

function resize() {
  const width = Math.max(1, canvas.clientWidth);
  const height = Math.max(1, canvas.clientHeight);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setSize(width, height, false);
}

function animate(time) {
  requestAnimationFrame(animate);

  // A stable 30 FPS is sufficient for idle motion and approximate lip sync.
  if (lastFrameTime && time - lastFrameTime < FRAME_INTERVAL) return;
  const elapsed = lastFrameTime ? time - lastFrameTime : FRAME_INTERVAL;
  const delta = Math.min(elapsed / 1000, 0.05);
  lastFrameTime = time;

  if (avatar && !vrm) {
    avatar.position.y = Math.sin(time * 0.0015) * 0.025;
    avatar.rotation.y = Math.sin(time * 0.00055) * 0.07;
    if (proceduralParts) {
      const talkPulse = talking ? (0.6 + Math.abs(Math.sin(time * 0.018)) * 1.7) : 1;
      proceduralParts.mouth.scale.y = talking ? talkPulse : proceduralParts.mouth.scale.y * 0.92 + 0.08;
      proceduralParts.armLeft.rotation.z = -0.16 + Math.sin(time * 0.0012) * 0.025;
      proceduralParts.armRight.rotation.z = 0.16 + Math.sin(time * 0.0012 + 1) * 0.025;

      blinkTimer += delta;
      if (blinkTimer > 3.5 + Math.random() * 2.8) {
        blinkValue = 0.13;
        blinkTimer = 0;
      }
      if (blinkValue > 0) blinkValue = Math.max(0, blinkValue - delta * 5.5);
      const blinkScale = Math.max(0.08, 1 - blinkValue * 7);
      for (const eye of proceduralParts.eyes) eye.scale.y = 0.083 * blinkScale;
    }
  }
  if (vrm) {
    vrm.update(delta);
    if (vrm.expressionManager) {
      try { vrm.expressionManager.setValue("aa", talking ? 0.45 + Math.abs(Math.sin(time * 0.014)) * 0.35 : 0); } catch (_) {}
    }
  }
  renderer.render(scene, camera);
}

window.Lumi3D = { setEmotion, setTalking, loadVRM };
createAvatar();
resize();
window.addEventListener("resize", resize);
requestAnimationFrame(animate);
loading.remove();
