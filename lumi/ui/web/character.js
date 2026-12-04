import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { VRMLoaderPlugin, VRMUtils } from "three-vrm";
import { FBXLoader } from "three/addons/loaders/FBXLoader.js";
import { MTLLoader } from "three/addons/loaders/MTLLoader.js";
import { OBJLoader } from "three/addons/loaders/OBJLoader.js";
import { STLLoader } from "three/addons/loaders/STLLoader.js";

const canvas = document.getElementById("avatar-canvas");
const loading = document.getElementById("loading");
const errorBox = document.getElementById("error");
const label = document.getElementById("model-label");

const scene = new THREE.Scene();
scene.background = new THREE.Color("#172123");
scene.fog = new THREE.Fog("#172123", 8, 18);

const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 80);
camera.position.set(0, 1.55, 6.15);
camera.lookAt(0, 1.28, 0);

const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: false,
  alpha: false,
  powerPreference: "low-power"
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;

scene.add(new THREE.HemisphereLight(0xf0eaff, 0x42354b, 2.1));
const keyLight = new THREE.DirectionalLight(0xffe9df, 2.25);
keyLight.position.set(-3, 5, 5);
scene.add(keyLight);
const fillLight = new THREE.DirectionalLight(0x91b2a8, 0.85);
fillLight.position.set(3, 2, -2);
scene.add(fillLight);

const floor = new THREE.Mesh(
  new THREE.CircleGeometry(2.4, 32),
  new THREE.MeshStandardMaterial({ color: "#1f2c2d", roughness: 1 })
);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -0.035;
scene.add(floor);

const halo = new THREE.Mesh(
  new THREE.TorusGeometry(1.05, 0.010, 4, 48),
  new THREE.MeshBasicMaterial({ color: "#789f94", transparent: true, opacity: 0.24 })
);
halo.rotation.x = -Math.PI / 2;
halo.position.y = 0.005;
scene.add(halo);

let avatar = null;
let vrm = null;
let talking = false;
let emotion = "neutral";
let blinkTimer = 0;
let blinkValue = 0;
let lastFrameTime = 0;
let frameInterval = 1000 / 30;
let performanceProfile = "balanced";
let parts = null;
let mixer = null;
let vrmIdleBones = null;

function mat(color, roughness = 0.82) {
  return new THREE.MeshStandardMaterial({ color, roughness, metalness: 0.02 });
}

function cube(parent, name, color, position, size, options = {}) {
  const mesh = new THREE.Mesh(
    new THREE.BoxGeometry(size[0], size[1], size[2]),
    mat(color, options.roughness ?? 0.82)
  );
  mesh.name = name;
  mesh.position.set(...position);
  if (options.rotation) mesh.rotation.set(...options.rotation);
  parent.add(mesh);
  return mesh;
}

function createPrototype() {
  const root = new THREE.Group();
  root.name = "LumiCubeHuman";

  const colors = {
    skin: "#dca98f",
    skinLight: "#e8b99f",
    hair: "#302d29",
    hairLight: "#4a4038",
    hoodie: "#587970",
    hoodieLight: "#78978c",
    hoodieDark: "#405c55",
    eyes: "#392f29",
    white: "#fffaf2",
    accent: "#dfbd7d",
    shoes: "#292f30"
  };

  // Legs and chunky sneakers: a complete, readable humanoid silhouette.
  cube(root, "left-leg", "#373044", [-0.235, 0.48, 0], [0.31, 0.72, 0.36]);
  cube(root, "right-leg", "#373044", [0.235, 0.48, 0], [0.31, 0.72, 0.36]);
  cube(root, "left-shoe", colors.shoes, [-0.24, 0.105, 0.075], [0.38, 0.19, 0.53]);
  cube(root, "right-shoe", colors.shoes, [0.24, 0.105, 0.075], [0.38, 0.19, 0.53]);
  cube(root, "left-sole", "#aaa1b8", [-0.24, 0.035, 0.08], [0.39, 0.045, 0.54]);
  cube(root, "right-sole", "#aaa1b8", [0.24, 0.035, 0.08], [0.39, 0.045, 0.54]);

  // Oversized hoodie, cuffs and a small front detail.
  cube(root, "hoodie-body", colors.hoodie, [0, 1.19, 0], [0.91, 0.92, 0.55]);
  cube(root, "hoodie-pocket", colors.hoodieDark, [0, 0.99, 0.286], [0.48, 0.22, 0.035]);
  cube(root, "hoodie-zip", colors.hoodieLight, [0, 1.19, 0.285], [0.025, 0.65, 0.018]);
  cube(root, "hoodie-string-left", colors.white, [-0.105, 1.48, 0.30], [0.025, 0.19, 0.025]);
  cube(root, "hoodie-string-right", colors.white, [0.105, 1.48, 0.30], [0.025, 0.19, 0.025]);
  cube(root, "hoodie-star", colors.accent, [0.28, 1.30, 0.302], [0.09, 0.09, 0.025]);

  // Arms are separate pivots, allowing subtle gestures while talking.
  const armLeft = new THREE.Group();
  armLeft.position.set(-0.53, 1.48, 0);
  root.add(armLeft);
  cube(armLeft, "left-sleeve", colors.hoodie, [-0.035, -0.31, 0], [0.32, 0.72, 0.38]);
  cube(armLeft, "left-cuff", colors.hoodieDark, [-0.035, -0.64, 0.015], [0.33, 0.12, 0.39]);
  cube(armLeft, "left-hand", colors.skin, [-0.035, -0.79, 0.035], [0.23, 0.20, 0.25]);

  const armRight = new THREE.Group();
  armRight.position.set(0.53, 1.48, 0);
  root.add(armRight);
  cube(armRight, "right-sleeve", colors.hoodie, [0.035, -0.31, 0], [0.32, 0.72, 0.38]);
  cube(armRight, "right-cuff", colors.hoodieDark, [0.035, -0.64, 0.015], [0.33, 0.12, 0.39]);
  cube(armRight, "right-hand", colors.skin, [0.035, -0.79, 0.035], [0.23, 0.20, 0.25]);

  cube(root, "neck", colors.skin, [0, 1.78, 0.015], [0.25, 0.25, 0.27]);

  // Pivoted cubic head. Facial features face +Z.
  const head = new THREE.Group();
  head.position.set(0, 2.18, 0.015);
  root.add(head);
  cube(head, "face", colors.skinLight, [0, 0, 0], [0.84, 0.82, 0.72]);

  // Back hair, top cap, block fringe and long side locks.
  cube(head, "hair-back", colors.hair, [0, 0.015, -0.385], [0.91, 0.91, 0.20]);
  cube(head, "hair-top", colors.hair, [0, 0.405, -0.015], [0.92, 0.20, 0.79]);
  cube(head, "hair-fringe-left", colors.hairLight, [-0.22, 0.255, 0.355], [0.40, 0.35, 0.16], { rotation: [0, 0, -0.12] });
  cube(head, "hair-fringe-center", colors.hair, [0.055, 0.285, 0.38], [0.33, 0.40, 0.15], { rotation: [0, 0, 0.08] });
  cube(head, "hair-fringe-right", colors.hairLight, [0.30, 0.19, 0.34], [0.24, 0.31, 0.16], { rotation: [0, 0, 0.18] });
  cube(head, "hair-side-left", colors.hair, [-0.405, -0.18, 0.015], [0.16, 0.78, 0.68]);
  cube(head, "hair-side-right", colors.hair, [0.405, -0.18, 0.015], [0.16, 0.78, 0.68]);
  cube(head, "hair-clip", colors.accent, [-0.34, 0.34, 0.45], [0.16, 0.075, 0.035]);

  const eyes = [];
  const brows = [];
  for (const x of [-0.205, 0.205]) {
    cube(head, "eye-white", colors.white, [x, 0.045, 0.374], [0.15, 0.17, 0.045]);
    const eye = cube(head, "eye", colors.eyes, [x, 0.04, 0.402], [0.085, 0.125, 0.035]);
    cube(head, "eye-shine", "#ffffff", [x - 0.018, 0.075, 0.425], [0.026, 0.035, 0.015]);
    const brow = cube(head, "eyebrow", colors.hair, [x, 0.18, 0.39], [0.16, 0.035, 0.035]);
    eyes.push(eye);
    brows.push(brow);
  }
  cube(head, "nose", "#d39a83", [0, -0.075, 0.39], [0.065, 0.075, 0.065]);
  const mouth = cube(head, "mouth", "#8e4e5c", [0, -0.205, 0.385], [0.12, 0.025, 0.035]);

  parts = { head, eyes, brows, mouth, armLeft, armRight, mouthBase: 0.025 };
  return root;
}

function applyEmotion(value) {
  if (!parts) return;
  const moods = {
    neutral: { mouth: 0.025, width: 0.12, tilt: 0, brow: 0 },
    happy: { mouth: 0.055, width: 0.15, tilt: -0.045, brow: -0.02 },
    sad: { mouth: 0.018, width: 0.10, tilt: 0.035, brow: 0.045 },
    angry: { mouth: 0.018, width: 0.12, tilt: 0, brow: -0.06 },
    surprised: { mouth: 0.075, width: 0.065, tilt: 0, brow: -0.09 },
    thinking: { mouth: 0.02, width: 0.075, tilt: 0.07, brow: 0.025 }
  };
  const mood = moods[value] || moods.neutral;
  parts.mouthRestScale = mood.mouth / parts.mouthBase;
  parts.mouth.scale.y = parts.mouthRestScale;
  parts.mouth.scale.x = mood.width / 0.12;
  parts.head.rotation.z = mood.tilt;
  parts.brows[0].rotation.z = mood.brow;
  parts.brows[1].rotation.z = -mood.brow;
}

function setPerformanceProfile(value) {
  const profiles = {
    economy: { fps: 20, pixelRatio: 0.85 },
    balanced: { fps: 30, pixelRatio: 1.0 },
    quality: { fps: 45, pixelRatio: 1.15 }
  };
  performanceProfile = profiles[value] ? value : "balanced";
  const profile = profiles[performanceProfile];
  frameInterval = 1000 / profile.fps;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, profile.pixelRatio));
  resize();
}

function captureVrmIdleBones(instance) {
  const humanoid = instance?.humanoid;
  if (!humanoid?.getNormalizedBoneNode) return null;
  const capture = (name) => {
    const node = humanoid.getNormalizedBoneNode(name);
    return node ? {
      node,
      x: node.rotation.x,
      y: node.rotation.y,
      z: node.rotation.z
    } : null;
  };
  return {
    head: capture("head"),
    spine: capture("spine") || capture("chest"),
    leftArm: capture("leftUpperArm"),
    rightArm: capture("rightUpperArm")
  };
}

function animateVrmIdle(time) {
  if (!vrmIdleBones) return;
  const { head, spine, leftArm, rightArm } = vrmIdleBones;
  if (head) {
    head.node.rotation.x = head.x + Math.sin(time * 0.0011) * 0.022;
    head.node.rotation.y = head.y + Math.sin(time * 0.00055) * 0.035;
  }
  if (spine) spine.node.rotation.x = spine.x + Math.sin(time * 0.0014) * 0.009;
  if (leftArm) leftArm.node.rotation.z = leftArm.z + Math.sin(time * 0.0012) * 0.018;
  if (rightArm) rightArm.node.rotation.z = rightArm.z + Math.sin(time * 0.0012 + 1.2) * 0.018;
}

function createAvatar() {
  avatar = createPrototype();
  scene.add(avatar);
  label.textContent = "LUMI · CUBE HUMAN";
  applyEmotion(emotion);
}

function disposeObject(root) {
  if (!root) return;
  root.traverse((node) => {
    if (node.geometry) node.geometry.dispose();
    if (!node.material) return;
    const materials = Array.isArray(node.material) ? node.material : [node.material];
    for (const material of materials) {
      for (const value of Object.values(material)) {
        if (value && value.isTexture) value.dispose();
      }
      material.dispose();
    }
  });
}

function releaseAvatar(root, oldVrm) {
  if (root) scene.remove(root);
  if (oldVrm) {
    try { VRMUtils.deepDispose(oldVrm.scene); } catch (_) {}
  } else {
    disposeObject(root);
  }
}

function frameModel(root, isVrm) {
  const framed = new THREE.Group();
  if (isVrm) root.rotation.y = Math.PI;
  framed.add(root);
  framed.updateMatrixWorld(true);

  const bounds = new THREE.Box3().setFromObject(framed);
  if (bounds.isEmpty()) throw new Error("O arquivo não contém geometria 3D visível.");
  const size = bounds.getSize(new THREE.Vector3());
  const center = bounds.getCenter(new THREE.Vector3());
  const largestDimension = Math.max(size.x, size.y, size.z);
  if (!Number.isFinite(largestDimension) || largestDimension <= 0) {
    throw new Error("Não consegui calcular o tamanho do modelo.");
  }

  // Automatically fit the selected model into the character viewport.
  const scale = 2.65 / largestDimension;
  framed.scale.setScalar(scale);
  framed.position.set(
    -center.x * scale,
    -bounds.min.y * scale,
    -center.z * scale
  );
  return framed;
}

async function loadObj(url) {
  const fileUrl = new URL(url);
  const filename = decodeURIComponent(fileUrl.pathname.split("/").pop() || "");
  const stem = filename.replace(/\.obj$/i, "");
  const basePath = new URL("./", fileUrl).href;

  try {
    const materials = await new MTLLoader()
      .setPath(basePath)
      .loadAsync(`${stem}.mtl`);
    materials.preload();
    const loader = new OBJLoader();
    loader.setMaterials(materials);
    return await loader.loadAsync(url);
  } catch (_) {
    // OBJ files without a matching MTL remain importable with a neutral material.
    return await new OBJLoader().loadAsync(url);
  }
}

async function loadModel(url, displayName = "Modelo 3D") {
  const extension = (new URL(url).pathname.split(".").pop() || "").toLowerCase();
  let root = null;
  let newVrm = null;
  let animations = [];

  try {
    if (["vrm", "glb", "gltf"].includes(extension)) {
      const loader = new GLTFLoader();
      loader.register((parser) => new VRMLoaderPlugin(parser));
      const gltf = await loader.loadAsync(url);
      root = gltf.scene;
      newVrm = gltf.userData.vrm || null;
      animations = gltf.animations || [];
      if (newVrm) {
        VRMUtils.removeUnnecessaryVertices(gltf.scene);
        VRMUtils.removeUnnecessaryJoints(gltf.scene);
      }
    } else if (extension === "fbx") {
      root = await new FBXLoader().loadAsync(url);
      animations = root.animations || [];
    } else if (extension === "obj") {
      root = await loadObj(url);
    } else if (extension === "stl") {
      const geometry = await new STLLoader().loadAsync(url);
      geometry.computeVertexNormals();
      root = new THREE.Group();
      root.add(new THREE.Mesh(
        geometry,
        new THREE.MeshStandardMaterial({ color: "#89a79c", roughness: 0.82 })
      ));
    } else {
      throw new Error("Formato não suportado. Use VRM, GLB, glTF, FBX, OBJ ou STL.");
    }

    if (!root) throw new Error("O arquivo não contém um modelo 3D válido.");
    const framed = frameModel(root, Boolean(newVrm));

    // Replace the previous character only after the new model loaded successfully.
    const previousAvatar = avatar;
    const previousVrm = vrm;
    releaseAvatar(previousAvatar, previousVrm);

    avatar = framed;
    vrm = newVrm;
    vrmIdleBones = newVrm ? captureVrmIdleBones(newVrm) : null;
    parts = null;
    mixer = null;
    scene.add(avatar);

    if (animations.length > 0 && !vrm) {
      mixer = new THREE.AnimationMixer(avatar);
      mixer.clipAction(animations[0]).play();
    }

    errorBox.hidden = true;
    label.textContent = `LUMI · ${String(displayName).slice(0, 32).toUpperCase()}`;
    setEmotion(emotion);
    return true;
  } catch (error) {
    console.error("3D model load failed:", error);
    errorBox.hidden = false;
    errorBox.textContent = `Não foi possível carregar esse modelo: ${error.message || "arquivo inválido"}`;
    return false;
  }
}

async function loadVRM(url) {
  return loadModel(url, "Modelo VRM");
}

function resetAvatar() {
  releaseAvatar(avatar, vrm);
  vrm = null;
  vrmIdleBones = null;
  mixer = null;
  parts = null;
  avatar = createPrototype();
  scene.add(avatar);
  errorBox.hidden = true;
  label.textContent = "LUMI · CUBE HUMAN";
  applyEmotion(emotion);
}

function setEmotion(value) {
  const allowed = ["neutral", "happy", "sad", "angry", "surprised", "thinking"];
  emotion = allowed.includes(value) ? value : "neutral";
  if (vrm?.expressionManager) {
    for (const name of ["happy", "sad", "angry", "surprised", "relaxed"]) {
      try { vrm.expressionManager.setValue(name, 0); } catch (_) {}
    }
    const map = { happy: "happy", sad: "sad", angry: "angry", surprised: "surprised", thinking: "relaxed" };
    if (map[emotion]) {
      try { vrm.expressionManager.setValue(map[emotion], 0.8); } catch (_) {}
    }
  } else {
    applyEmotion(emotion);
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
  if (document.hidden) { lastFrameTime = time; return; }
  if (lastFrameTime && time - lastFrameTime < frameInterval) return;
  const delta = Math.min((time - (lastFrameTime || time - frameInterval)) / 1000, 0.05);
  lastFrameTime = time;

  if (avatar && !vrm) {
    avatar.position.y = Math.sin(time * 0.0017) * 0.028;
    avatar.rotation.y = Math.sin(time * 0.00062) * 0.07;
    avatar.rotation.z = Math.sin(time * 0.0009) * 0.009;
    if (parts) {
      parts.head.rotation.x = Math.sin(time * 0.00115) * 0.027;
      parts.head.rotation.y = Math.sin(time * 0.0007) * 0.045;
      parts.armLeft.rotation.z = -0.075 + Math.sin(time * 0.0015 + 0.5) * 0.045;
      parts.armRight.rotation.z = 0.075 + Math.sin(time * 0.0015 + 1.4) * 0.045;
      if (talking) {
        parts.armRight.rotation.z += Math.sin(time * 0.005) * 0.10;
      }
      const mouthTarget = talking
        ? 1.0 + Math.abs(Math.sin(time * 0.017)) * 1.4
        : (parts.mouthRestScale || 1);
      parts.mouth.scale.y += (mouthTarget - parts.mouth.scale.y) * 0.24;
      blinkTimer += delta;
      if (blinkTimer > 3.4 + Math.random() * 2.6) {
        blinkValue = 0.12;
        blinkTimer = 0;
      }
      blinkValue = Math.max(0, blinkValue - delta * 5.5);
      const eyeScale = Math.max(0.08, 1 - blinkValue * 7.5);
      for (const eye of parts.eyes) eye.scale.y = 0.125 * eyeScale;
    }
  }

  if (mixer) mixer.update(delta);
  if (avatar && !vrm && !parts) {
    avatar.rotation.y = Math.sin(time * 0.00035) * 0.025;
  }
  if (vrm) {
    vrm.update(delta);
    animateVrmIdle(time);
    if (vrm.expressionManager) {
      try { vrm.expressionManager.setValue("aa", talking ? 0.45 + Math.abs(Math.sin(time * 0.014)) * 0.35 : 0); } catch (_) {}
    }
  }
  halo.rotation.z += 0.0008;
  renderer.render(scene, camera);
}

window.Lumi3D = { setEmotion, setTalking, setPerformanceProfile, loadVRM, loadModel, resetAvatar };
createAvatar();
resize();
window.addEventListener("resize", resize);
requestAnimationFrame(animate);
setPerformanceProfile(performanceProfile);
loading.remove();
