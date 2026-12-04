import * as THREE from "three";
import { CharacterMotionEngine } from "./character_motion.js";
import { FacialEngine } from "./facial_engine.js";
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
const motionLabel = document.getElementById("model-motion");

const scene = new THREE.Scene();
scene.background = new THREE.Color("#17151d");
scene.fog = new THREE.Fog("#17151d", 8, 18);

const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 80);
// Portrait-style half-body framing: keep the face, shoulders and upper torso prominent.
camera.position.set(0, 1.86, 3.75);
camera.lookAt(0, 1.78, 0);

const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  alpha: false,
  powerPreference: "low-power"
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.12));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;

scene.add(new THREE.HemisphereLight(0xf4edff, 0x463a58, 2.1));
const keyLight = new THREE.DirectionalLight(0xffefff, 2.25);
keyLight.position.set(-3, 5, 5);
scene.add(keyLight);
const fillLight = new THREE.DirectionalLight(0xb9a4ef, 0.85);
fillLight.position.set(3, 2, -2);
scene.add(fillLight);

const floor = new THREE.Mesh(
  new THREE.CircleGeometry(2.4, 32),
  new THREE.MeshStandardMaterial({ color: "#282331", roughness: 1 })
);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -0.035;
scene.add(floor);

const halo = new THREE.Mesh(
  new THREE.TorusGeometry(1.05, 0.010, 4, 48),
  new THREE.MeshBasicMaterial({ color: "#bda6ef", transparent: true, opacity: 0.24 })
);
halo.rotation.x = -Math.PI / 2;
halo.position.y = 0.005;
scene.add(halo);

let avatar = null;
let vrm = null;
let talking = false;
let emotion = "neutral";
let lastFrameTime = 0;
let frameInterval = 1000 / 30;
let performanceProfile = "balanced";
let adaptivePixelRatio = 1.12;
let adaptiveSampleCount = 0;
let mixer = null;
let vrmIdleBones = null;
let genericRig = null;
let motionEngine = null;
let facialEngine = null;
let cameraDistance = 3.75;
let cameraAimX = 0;
let cameraAimY = 1.78;
let cameraYaw = 0;
let pointerDrag = null;
let avatarIsImported = false;
let behaviorState = "idle";
let loadGeneration = 0;
let modelLoadCount = 0;
let lastFpsSample = 0;
let fpsFrames = 0;
let currentFps = 0;
let webglAvailable = true;
let activeBehavior = {
  gaze: "user", head: "neutral", gesture: "none",
  posture: "relaxed", intensity: 0, duration: 0
};
let behaviorStartedAt = 0;
let behaviorExpiresAt = 0;

function setPerformanceProfile(value) {
  const profiles = {
    economy: { fps: 24, pixelRatio: 0.85 },
    balanced: { fps: 30, pixelRatio: 1.12 },
    quality: { fps: 45, pixelRatio: 1.3 }
  };
  performanceProfile = profiles[value] ? value : "balanced";
  const profile = profiles[performanceProfile];
  frameInterval = 1000 / profile.fps;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, profile.pixelRatio));
  adaptivePixelRatio = Math.min(window.devicePixelRatio || 1, profile.pixelRatio);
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
    neck: capture("neck"),
    spine: capture("spine") || capture("chest"),
    chest: capture("upperChest") || capture("chest"),
    leftArm: capture("leftUpperArm"),
    rightArm: capture("rightUpperArm"),
    leftLowerArm: capture("leftLowerArm"),
    rightLowerArm: capture("rightLowerArm"),
    leftHand: capture("leftHand"),
    rightHand: capture("rightHand"),
    leftEye: capture("leftEye"),
    rightEye: capture("rightEye"),
    leftShoulder: capture("leftShoulder"),
    rightShoulder: capture("rightShoulder"),
    leftLeg: capture("leftUpperLeg"),
    rightLeg: capture("rightUpperLeg"),
    jaw: capture("jaw")
  };
}

function animateVrmIdle(time) {
  if (!vrmIdleBones || mixer) return;
  const b = vrmIdleBones;
  const talkingMotion = behaviorState === "speaking" ? 1 : 0;
  const attentive = behaviorState === "listening" ? 1 : 0;
  const thinking = behaviorState === "thinking" ? 1 : 0;
  const breath = Math.sin(time * 0.00165);
  const sway = Math.sin(time * 0.00072);
  if (b.head) {
    b.head.node.rotation.x = b.head.x + Math.sin(time * 0.0011) * 0.025 - attentive * 0.035 + thinking * 0.025;
    b.head.node.rotation.y = b.head.y + sway * 0.04;
    b.head.node.rotation.z = b.head.z + Math.sin(time * 0.0008) * 0.012;
  }
  if (b.neck) b.neck.node.rotation.x = b.neck.x + breath * 0.008;
  if (b.spine) {
    b.spine.node.rotation.x = b.spine.x + breath * 0.012;
    b.spine.node.rotation.y = b.spine.y + sway * 0.012;
  }
  if (b.chest && b.chest.node !== b.spine?.node) b.chest.node.rotation.x = b.chest.x + breath * 0.009;
  if (b.leftArm) b.leftArm.node.rotation.z = b.leftArm.z - 0.018 - Math.sin(time * 0.0012) * 0.018 - talkingMotion * Math.max(0, Math.sin(time * 0.004)) * 0.12;
  if (b.rightArm) b.rightArm.node.rotation.z = b.rightArm.z + 0.018 + Math.sin(time * 0.0012 + 1.2) * 0.018 + talkingMotion * Math.max(0, Math.sin(time * 0.004 + 1.2)) * 0.14;
  if (b.leftShoulder) b.leftShoulder.node.rotation.x = b.leftShoulder.x + breath * 0.012;
  if (b.rightShoulder) b.rightShoulder.node.rotation.x = b.rightShoulder.x + breath * 0.012;
  if (b.leftLeg) b.leftLeg.node.rotation.x = b.leftLeg.x + Math.sin(time * 0.0011) * 0.008;
  if (b.rightLeg) b.rightLeg.node.rotation.x = b.rightLeg.x + Math.sin(time * 0.0011 + 1.2) * 0.008;
}

function behaviorCommandWeight(time) {
  if (!behaviorStartedAt || activeBehavior.intensity <= 0) return 0;
  const elapsed = time - behaviorStartedAt;
  const remaining = behaviorExpiresAt - time;
  if (elapsed < 0 || remaining <= 0) return 0;
  const fadeIn = Math.min(1, elapsed / 360);
  const fadeOut = remaining < 520 ? Math.max(0, remaining / 520) : 1;
  return activeBehavior.intensity * fadeIn * fadeOut;
}

function applyBehaviorCommand(value) {
  const command = value && typeof value === "object" ? value : {};
  const gazeOptions = ["user", "left", "right", "down", "away"];
  const headOptions = ["neutral", "tilt_left", "tilt_right", "nod_yes", "nod_no"];
  const gestureOptions = ["none", "explain", "small_wave", "thinking", "shrug", "open_hands", "agreement"];
  const postureOptions = ["relaxed", "attentive", "thinking", "upright"];
  const gaze = gazeOptions.includes(command.gaze) ? command.gaze : "user";
  const head = headOptions.includes(command.head) ? command.head : "neutral";
  const gesture = gestureOptions.includes(command.gesture) ? command.gesture : "none";
  const posture = postureOptions.includes(command.posture) ? command.posture : "relaxed";
  const rawIntensity = Number(command.intensity);
  const rawDuration = Number(command.duration);
  const intensity = Number.isFinite(rawIntensity) ? Math.max(0, Math.min(1, rawIntensity)) : 0;
  const duration = Number.isFinite(rawDuration) ? Math.max(0, Math.min(8, rawDuration)) : 0;
  activeBehavior = { gaze, head, gesture, posture, intensity, duration };
  behaviorStartedAt = performance.now();
  behaviorExpiresAt = behaviorStartedAt + duration * 1000;
}

function addBoneMotion(bone, x = 0, y = 0, z = 0) {
  if (!bone?.node) return;
  bone.node.rotation.x += x;
  bone.node.rotation.y += y;
  bone.node.rotation.z += z;
}

function applyBehaviorPose(time) {
  const weight = behaviorCommandWeight(time);
  if (weight <= 0.001) return;
  const rig = vrm ? vrmIdleBones : genericRig;
  if (!rig) return;
  const gazeYaw = { user: 0, left: -0.13, right: 0.13, down: 0.04, away: Math.sin(time * 0.001) * 0.16 }[activeBehavior.gaze] || 0;
  const gazePitch = activeBehavior.gaze === "down" ? 0.09 : 0;
  const headTilt = { neutral: 0, tilt_left: 0.13, tilt_right: -0.13, nod_yes: 0, nod_no: 0 }[activeBehavior.head] || 0;
  const headNod = activeBehavior.head === "nod_yes" ? 0.11 : activeBehavior.head === "nod_no" ? -0.085 : 0;
  addBoneMotion(rig.head, (gazePitch + headNod) * weight, gazeYaw * weight, headTilt * weight);
  const postureLean = { relaxed: 0, attentive: -0.035, thinking: 0.025, upright: -0.018 }[activeBehavior.posture] || 0;
  addBoneMotion(rig.spine || rig.chest, postureLean * weight, 0, 0);
  addBoneMotion(rig.neck, postureLean * weight * 0.35, 0, 0);
  switch (activeBehavior.gesture) {
    case "explain":
      addBoneMotion(rig.rightArm, -0.05 * weight, 0, 0.25 * weight);
      addBoneMotion(rig.rightLowerArm, -0.04 * weight, 0, 0.16 * weight);
      addBoneMotion(rig.leftArm, 0, 0, -0.08 * weight);
      break;
    case "small_wave":
      addBoneMotion(rig.rightArm, -0.08 * weight, 0, 0.38 * weight);
      addBoneMotion(rig.rightLowerArm, -0.18 * weight, 0, 0.36 * weight);
      addBoneMotion(rig.rightHand, 0, 0, 0.12 * weight);
      break;
    case "thinking":
      addBoneMotion(rig.rightArm, 0.08 * weight, 0, 0.16 * weight);
      addBoneMotion(rig.rightLowerArm, -0.12 * weight, 0, 0.24 * weight);
      break;
    case "shrug":
      addBoneMotion(rig.leftArm, 0, 0, -0.20 * weight);
      addBoneMotion(rig.rightArm, 0, 0, 0.20 * weight);
      addBoneMotion(rig.leftShoulder, 0, 0, -0.06 * weight);
      addBoneMotion(rig.rightShoulder, 0, 0, 0.06 * weight);
      break;
    case "open_hands":
      addBoneMotion(rig.leftArm, -0.04 * weight, 0, -0.28 * weight);
      addBoneMotion(rig.rightArm, -0.04 * weight, 0, 0.28 * weight);
      addBoneMotion(rig.leftLowerArm, 0, 0, -0.10 * weight);
      addBoneMotion(rig.rightLowerArm, 0, 0, 0.10 * weight);
      break;
    case "agreement":
      addBoneMotion(rig.rightArm, -0.02 * weight, 0, 0.12 * weight);
      addBoneMotion(rig.rightLowerArm, -0.04 * weight, 0, 0.08 * weight);
      break;
  }
  addBoneMotion(rig.leftEye, 0, gazeYaw * weight * 0.55, gazePitch * weight * 0.45);
  addBoneMotion(rig.rightEye, 0, gazeYaw * weight * 0.55, gazePitch * weight * 0.45);
}
function normalizedBoneName(value) {
  return String(value || "").toLowerCase().replace(/[^a-z0-9]/g, "").replace(/^mixamorig/, "");
}

function findRigBone(root, patterns) {
  const bones = [];
  root.traverse((node) => {
    if (!node.isBone) return;
    bones.push({ node, name: normalizedBoneName(node.name) });
  });
  for (const pattern of patterns) {
    const match = bones.find((entry) => pattern.test(entry.name));
    if (match) {
      return {
        node: match.node,
        x: match.node.rotation.x,
        y: match.node.rotation.y,
        z: match.node.rotation.z
      };
    }
  }
  return null;
}

function captureGenericRig(root) {
  const mouthNames = new Set([
    "aa", "visemeaa", "visemea", "mouthopen", "openmouth",
    "jawopen", "fclmtha", "vrcvvisemeaa", "moutha"
  ]);
  const mouthMorphs = [];
  genericVisemes = [];

  root.traverse((node) => {
    if (!node.isMesh || !node.morphTargetDictionary || !node.morphTargetInfluences) return;
    for (const [name, index] of Object.entries(node.morphTargetDictionary)) {
      const normalized = normalizedBoneName(name);
      const viseme = Object.entries(VISEME_ALIASES).find(([, aliases]) => aliases.includes(normalized))?.[0];
      if (viseme) genericVisemes.push({ mesh: node, index, viseme });
      if (!mouthNames.has(normalized) && !viseme) continue;
      mouthMorphs.push({
        mesh: node,
        index,
        base: Number(node.morphTargetInfluences[index] || 0)
      });
    }
  });

  const rig = {
    head: findRigBone(root, [/head$/]),
    neck: findRigBone(root, [/neck$/]),
    spine: findRigBone(root, [/upperchest$/, /chest$/, /spine[0-9]*$/]),
    leftArm: findRigBone(root, [/leftupperarm$/, /leftarm$/, /upperarml$/, /arml$/]),
    rightArm: findRigBone(root, [/rightupperarm$/, /rightarm$/, /upperarmr$/, /armr$/]),
    leftLowerArm: findRigBone(root, [/leftforearm$/, /leftlowerarm$/, /forearml$/]),
    rightLowerArm: findRigBone(root, [/rightforearm$/, /rightlowerarm$/, /forearmr$/]),
    leftHand: findRigBone(root, [/lefthand$/, /handl$/]),
    rightHand: findRigBone(root, [/righthand$/, /handr$/]),
    leftEye: findRigBone(root, [/lefteye$/]),
    rightEye: findRigBone(root, [/righteye$/]),
    leftLeg: findRigBone(root, [/leftupperleg$/, /leftupleg$/, /leftthigh$/, /leftleg$/]),
    rightLeg: findRigBone(root, [/rightupperleg$/, /rightupleg$/, /rightthigh$/, /rightleg$/]),
    jaw: findRigBone(root, [/jaw$/, /mandible$/]),
    mouthMorphs
  };
  rig.hasBodyRig = Boolean(
    rig.head || rig.neck || rig.spine || rig.leftArm || rig.rightArm ||
    rig.leftLeg || rig.rightLeg
  );
  rig.hasMouth = Boolean(rig.jaw || mouthMorphs.length);
  return rig;
}

function animateGenericRig(time, animateBody = true) {
  if (!genericRig) return;
  const rig = genericRig;

  if (animateBody) {
    if (rig.head) {
      rig.head.node.rotation.x = rig.head.x + Math.sin(time * 0.00105) * 0.035;
      rig.head.node.rotation.y = rig.head.y + Math.sin(time * 0.00063) * 0.055;
    }
    if (rig.neck) {
      rig.neck.node.rotation.x = rig.neck.x + Math.sin(time * 0.0011) * 0.018;
    }
    if (rig.spine) {
      rig.spine.node.rotation.x = rig.spine.x + Math.sin(time * 0.00145) * 0.014;
      rig.spine.node.rotation.y = rig.spine.y + Math.sin(time * 0.0007) * 0.012;
    }
    if (rig.leftArm) {
      const gesture = talking ? Math.sin(time * 0.005) * 0.11 : Math.sin(time * 0.0012) * 0.025;
      rig.leftArm.node.rotation.z = rig.leftArm.z - gesture;
    }
    if (rig.rightArm) {
      const gesture = talking ? Math.sin(time * 0.005 + 1.1) * 0.13 : Math.sin(time * 0.0012 + 1.1) * 0.025;
      rig.rightArm.node.rotation.z = rig.rightArm.z + gesture;
    }
    if (rig.leftLeg) {
      rig.leftLeg.node.rotation.x = rig.leftLeg.x + Math.sin(time * 0.0011) * 0.012;
    }
    if (rig.rightLeg) {
      rig.rightLeg.node.rotation.x = rig.rightLeg.x + Math.sin(time * 0.0011 + 1.2) * 0.012;
    }
  }

  const mouthOpen = talking ? 0.42 + Math.abs(Math.sin(time * 0.017)) * 0.48 : 0;
  // Preserve authored jaw and face animation when an imported clip is playing.
  if (rig.jaw && (!mixer || talking)) {
    const jawTarget = talking ? 0.10 + mouthOpen * 0.12 : 0;
    rig.jaw.node.rotation.x = rig.jaw.x + jawTarget;
  }
  if (!mixer || talking) {
    for (const morph of rig.mouthMorphs) {
      morph.mesh.morphTargetInfluences[morph.index] = Math.max(
        0, Math.min(1, morph.base + mouthOpen)
      );
    }
  }
}

function createAvatar() {
  avatar = null;
  label.textContent = "NENHUM MODELO 3D";
  if (motionLabel) motionLabel.textContent = "IMPORTE UM MODELO PARA COMEÇAR";
}

function improveMaterialSampling(root) {
  const maxAnisotropy = renderer.capabilities.getMaxAnisotropy();
  const textureQuality = performanceProfile === "economy" ? 1 : performanceProfile === "balanced" ? 2 : 4;
  root.traverse((node) => {
    const materials = Array.isArray(node.material) ? node.material : [node.material];
    for (const material of materials) {
      if (!material) continue;
      for (const value of Object.values(material)) {
        if (value && value.isTexture) {
          value.minFilter = THREE.LinearMipmapLinearFilter;
          value.magFilter = THREE.LinearFilter;
          value.anisotropy = Math.min(textureQuality, maxAnisotropy);
          value.needsUpdate = true;
        }
      }
      material.needsUpdate = true;
    }
  });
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
  const generation = ++loadGeneration;
  modelLoadCount += 1;
  console.info("[Lumi3D] model-load-start", { generation, modelLoadCount, displayName, at: performance.now() });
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
    if (generation !== loadGeneration) {
      releaseAvatar(root, newVrm);
      console.info("[Lumi3D] stale-load-discarded", { generation });
      return false;
    }
    improveMaterialSampling(root);
    const framed = frameModel(root, Boolean(newVrm));

    // Replace the previous character only after the new model loaded successfully.
    const previousAvatar = avatar;
    const previousVrm = vrm;
    releaseAvatar(previousAvatar, previousVrm);

    avatar = framed;
    vrm = newVrm;
    vrmIdleBones = newVrm ? captureVrmIdleBones(newVrm) : null;
    genericRig = captureGenericRig(root);
    motionEngine = new CharacterMotionEngine(THREE, root, newVrm);
    facialEngine = new FacialEngine(THREE, root, newVrm);
    facialEngine.setEmotion(emotion);
    avatarIsImported = true;
    mixer = null;
    scene.add(avatar);

    if (animations.length > 0) {
      // Play the first embedded clip for both generic rigs and VRM files.
      mixer = new THREE.AnimationMixer(vrm ? vrm.scene : avatar);
      mixer.clipAction(animations[0]).reset().play();
    }
    console.info("[Lumi3D] model-load-success", { generation, modelLoadCount, hasVrm: Boolean(vrm), clips: animations.length });

    if (motionLabel) {
      if (vrm) {
        const vrmHasMouth = Boolean(
          (vrm.expressionManager?.getExpression?.("aa")) ||
          genericRig.hasMouth || vrmIdleBones?.jaw
        );
        motionLabel.textContent = vrmHasMouth
          ? "VRM · BOCA ARTICULÁVEL"
          : "VRM · SEM BOCA ARTICULADA";
      } else {
        const bodyStatus = mixer
          ? "ANIMAÇÃO DO ARQUIVO"
          : genericRig.hasBodyRig
            ? "MOVIMENTO AUTOMÁTICO"
            : "MOVIMENTO BÁSICO";
        const mouthStatus = genericRig.hasMouth ? "BOCA" : "SEM BOCA ARTICULADA";
        motionLabel.textContent = `${bodyStatus} · ${mouthStatus}`;
      }
    }

    errorBox.hidden = true;
    label.textContent = `LUMI · ${String(displayName).slice(0, 32).toUpperCase()}`;
    setEmotion(emotion);
    return true;
  } catch (error) {
    console.error("[Lumi3D] model-load-failed", { generation, error });
    if (generation === loadGeneration) {
      errorBox.hidden = false;
      errorBox.textContent = `Não foi possível carregar esse modelo: ${error.message || "arquivo inválido"}`;
    }
    return false;
  }
}

async function loadVRM(url) {
  return loadModel(url, "Modelo VRM");
}

function resetAvatar() {
  loadGeneration += 1;
  releaseAvatar(avatar, vrm);
  avatar = null;
  vrm = null;
  motionEngine?.dispose();
  facialEngine?.dispose();
  motionEngine = null;
  facialEngine = null;
  vrmIdleBones = null;
  genericRig = null;
  avatarIsImported = false;
  mixer = null;
  activeBehavior = { gaze: "user", head: "neutral", gesture: "none", posture: "relaxed", intensity: 0, duration: 0 };
  behaviorStartedAt = 0;
  behaviorExpiresAt = 0;
  errorBox.hidden = true;
  label.textContent = "NENHUM MODELO 3D";
  if (motionLabel) motionLabel.textContent = "IMPORTE UM MODELO PARA COMEÇAR";
}

function setEmotion(value) {
  const allowed = ["neutral", "happy", "sad", "angry", "surprised", "thinking"];
  emotion = allowed.includes(value) ? value : "neutral";
  facialEngine?.setEmotion(emotion);
  if (vrm?.expressionManager) {
    for (const name of ["happy", "sad", "angry", "surprised", "relaxed"]) {
      try { vrm.expressionManager.setValue(name, 0); } catch (_) {}
    }
    const map = { happy: "happy", sad: "sad", angry: "angry", surprised: "surprised", thinking: "relaxed" };
    if (map[emotion]) {
      try { vrm.expressionManager.setValue(map[emotion], 0.8); } catch (_) {}
    }
  }
}

function setTalking(value) {
  talking = Boolean(value);
  if (talking) behaviorState = "speaking";
  else if (behaviorState === "speaking") behaviorState = "idle";
}

function setBehaviorState(value) {
  const allowed = ["idle", "listening", "thinking", "speaking"];
  behaviorState = allowed.includes(value) ? value : "idle";
  talking = behaviorState === "speaking";
  if (motionLabel && avatar) {
    const labels = { idle: "IDLE", listening: "LISTENING", thinking: "THINKING", speaking: "SPEAKING" };
    motionLabel.textContent = `${vrm ? "VRM" : "3D"} · ${labels[behaviorState]}`;
  }
}

const VISEME_ALIASES = {
  aa: ["aa", "visemeaa", "mouthopen", "moutha", "fclmtha", "vrcvvisemeaa"],
  ee: ["ee", "visimee", "visemee", "mouthee", "fclmthe", "vrcvvisimee", "vrcvvisemee"],
  ih: ["ih", "visime", "visimei", "mouthi", "fclmthi", "vrcvviseme"],
  oh: ["oh", "visemeo", "visimo", "visemoo", "moutho", "fclmtho", "vrcvvisemoo"],
  ou: ["ou", "visemeu", "visimu", "visemuu", "mouthu", "fclmthu", "vrcvvisemuu"]
};
const VISEME_ORDER = ["aa", "ee", "ih", "oh", "ou"];
let lipSyncText = "";
let lipSyncTimeline = [];
let lipSyncProgress = 0;
let lipSyncActive = false;
let genericVisemes = [];

function phonemeForChar(char) {
  const c = char.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  if ("aáãâ".includes(c)) return "aa";
  if ("eéiê".includes(c)) return "ee";
  if ("ií".includes(c)) return "ih";
  if ("oóõô".includes(c)) return "oh";
  if ("uú".includes(c)) return "ou";
  return null;
}

function buildLipSyncTimeline(text) {
  const chars = Array.from(String(text || "").toLowerCase());
  const events = [];
  let cursor = 0;
  for (let i = 0; i < chars.length; i += 1) {
    const char = chars[i];
    const viseme = phonemeForChar(char);
    const isSpace = /\s/.test(char);
    const weight = isSpace ? 1.8 : /[.,!?;:]/.test(char) ? 2.8 : /[bcdfghjklmnpqrstvwxyz]/i.test(char) ? 0.48 : 1;
    if (viseme) events.push({ start: cursor, end: cursor + weight, viseme, strength: 0.72 });
    cursor += weight;
  }
  if (!events.length) return [];
  const total = Math.max(cursor, 1);
  return events.map((event) => ({
    start: event.start / total,
    end: event.end / total,
    viseme: event.viseme,
    strength: event.strength
  }));
}

function setLipSyncText(text) {
  lipSyncText = String(text || "");
  lipSyncTimeline = buildLipSyncTimeline(lipSyncText);
  lipSyncProgress = 0;
  lipSyncActive = Boolean(lipSyncTimeline.length);
}

function setLipSyncProgress(progress) {
  lipSyncProgress = Math.max(0, Math.min(1, Number(progress) || 0));
  if (lipSyncProgress >= 1) lipSyncActive = false;
}

function currentVisemeWeights() {
  const weights = { aa: 0, ee: 0, ih: 0, oh: 0, ou: 0 };
  if (!lipSyncActive || !lipSyncTimeline.length) return weights;
  const p = lipSyncProgress;
  let active = null;
  for (const event of lipSyncTimeline) {
    if (p >= event.start && p <= event.end) { active = event; break; }
  }
  if (!active) return weights;
  const center = (active.start + active.end) / 2;
  const half = Math.max((active.end - active.start) / 2, 0.0001);
  const envelope = Math.max(0, 1 - Math.abs(p - center) / half);
  weights[active.viseme] = active.strength * (0.35 + envelope * 0.65);
  return weights;
}

function applyLipSync() {
  const weights = currentVisemeWeights();
  const anyViseme = Object.values(weights).some((value) => value > 0.02);
  if (vrm?.expressionManager) {
    for (const name of VISEME_ORDER) {
      try {
        if (vrm.expressionManager.getExpression?.(name)) {
          vrm.expressionManager.setValue(name, weights[name]);
        }
      } catch (_) {}
    }
  }
  for (const item of genericVisemes) {
    const value = weights[item.viseme] || 0;
    item.mesh.morphTargetInfluences[item.index] = value;
  }
  if (!anyViseme && talking) {
    const fallback = 0.12 + Math.abs(Math.sin(performance.now() * 0.014)) * 0.12;
    if (vrm?.expressionManager && vrm.expressionManager.getExpression?.("aa")) {
      try { vrm.expressionManager.setValue("aa", fallback); } catch (_) {}
    }
  }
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
  const rawDelta = (time - (lastFrameTime || time - frameInterval)) / 1000;
  const delta = Math.max(0.001, Math.min(rawDelta, 0.05));
  lastFrameTime = time;
  fpsFrames += 1;
  if (!lastFpsSample) lastFpsSample = time;
  if (time - lastFpsSample >= 1000) {
    currentFps = Math.round(fpsFrames * 1000 / (time - lastFpsSample));
    fpsFrames = 0;
    lastFpsSample = time;
    adaptiveSampleCount += 1;
    if (adaptiveSampleCount % 3 === 0) {
      const limits = { economy: [0.65, 0.85], balanced: [0.78, 1.12], quality: [0.9, 1.3] }[performanceProfile];
      const targetFps = { economy: 24, balanced: 30, quality: 45 }[performanceProfile];
      if (currentFps < targetFps - 5) adaptivePixelRatio = Math.max(limits[0], adaptivePixelRatio - 0.08);
      else if (currentFps > targetFps + 7) adaptivePixelRatio = Math.min(limits[1], adaptivePixelRatio + 0.035);
      const ratio = Math.min(window.devicePixelRatio || 1, adaptivePixelRatio);
      if (Math.abs(renderer.getPixelRatio() - ratio) > 0.025) {
        renderer.setPixelRatio(ratio);
        resize();
      }
    }
    updateDiagnostics();
  }

  if (avatar && !vrm) {
    const idleBob = 0.018;
    const idleTurn = 0.055;
    avatar.position.y = Math.sin(time * 0.0017) * idleBob;
    avatar.rotation.y = Math.sin(time * 0.00062) * idleTurn;
    avatar.rotation.z = Math.sin(time * 0.0009) * 0.004;
  }

  // Remove procedural offsets before advancing the authored mixer, then reapply
  // them on top of the new clip pose to prevent cumulative rotation drift.
  facialEngine?.beginFrame();
  motionEngine?.beginFrame();
  if (mixer) mixer.update(delta);
  motionEngine?.update(time, behaviorState, activeBehavior, behaviorCommandWeight(time), emotion);
  facialEngine?.update(time);
  if (vrm) {
    vrm.update(delta);
    if (vrm.expressionManager) {
      const hasAaExpression =
        typeof vrm.expressionManager.getExpression !== "function" ||
        Boolean(vrm.expressionManager.getExpression("aa"));
      if (hasAaExpression) {
        try {
          vrm.expressionManager.setValue("aa", talking ? 0.18 + Math.abs(Math.sin(time * 0.014)) * 0.22 : 0);
        } catch (_) {
          if (genericRig?.hasMouth) animateGenericRig(time, false);
        }
      } else if (genericRig?.hasMouth) {
        animateGenericRig(time, false);
      } else if (vrmIdleBones?.jaw) {
        const jaw = vrmIdleBones.jaw;
        jaw.node.rotation.x = jaw.x + (talking ? 0.08 + Math.abs(Math.sin(time * 0.014)) * 0.06 : 0);
      }
    } else if (genericRig?.hasMouth) {
      animateGenericRig(time, false);
    } else if (vrmIdleBones?.jaw) {
      const jaw = vrmIdleBones.jaw;
      jaw.node.rotation.x = jaw.x + (talking ? 0.08 + Math.abs(Math.sin(time * 0.014)) * 0.06 : 0);
    }
  } else if (genericRig?.hasMouth) {
    animateGenericRig(time, false);
  }
  applyLipSync();
  halo.rotation.z += 0.0008;
  renderer.render(scene, camera);
}

function updateDiagnostics() {
  const fps = document.getElementById("diag-fps");
  const modelStatus = document.getElementById("diag-model");
  const motionStatus = document.getElementById("diag-motion");
  const webglStatus = document.getElementById("diag-webgl");
  if (fps) fps.textContent = String(currentFps);
  if (modelStatus) modelStatus.textContent = avatar ? "Carregado" : "Ausente";
  if (motionStatus) {
    if (!avatar) motionStatus.textContent = "Parada";
    else {
      const f = motionEngine?.features;
      const parts = f ? [f.head ? "cabeça" : "", f.arms ? "braços" : "", facialEngine?.capabilities().eyes ? "olhos" : ""].filter(Boolean) : [];
      motionStatus.textContent = (mixer ? "Clipe + " : "") + behaviorState + (parts.length ? " · " + parts.join(" + ") : "");
    }
  }
  if (webglStatus) webglStatus.textContent = webglAvailable ? "Ativo" : "Perdido";
}

canvas.addEventListener("webglcontextlost", (event) => {
  event.preventDefault();
  webglAvailable = false;
  console.error("[Lumi3D] webgl-context-lost", { at: performance.now(), modelLoadCount });
  updateDiagnostics();
});
canvas.addEventListener("webglcontextrestored", () => {
  webglAvailable = true;
  console.info("[Lumi3D] webgl-context-restored", { at: performance.now(), modelLoadCount });
  updateDiagnostics();
});
window.addEventListener("pagehide", () => {
  console.warn("[Lumi3D] pagehide", { at: performance.now(), modelLoadCount });
});

function applyCameraFraming() {
  camera.position.set(cameraAimX + Math.sin(cameraYaw) * cameraDistance, cameraAimY + 0.08, Math.cos(cameraYaw) * cameraDistance);
  camera.lookAt(cameraAimX, cameraAimY, 0);
}
function setCameraFraming(options = {}) {
  if (Number.isFinite(Number(options.distance))) cameraDistance = Math.max(2.35, Math.min(6.8, Number(options.distance)));
  if (Number.isFinite(Number(options.height))) cameraAimY = Math.max(0.8, Math.min(2.4, Number(options.height)));
  applyCameraFraming();
}
canvas.addEventListener("wheel", (event) => {
  event.preventDefault();
  cameraDistance = Math.max(2.35, Math.min(6.8, cameraDistance + event.deltaY * 0.003));
  applyCameraFraming();
}, { passive: false });
canvas.addEventListener("pointerdown", (event) => {
  if (event.button !== 0) return;
  pointerDrag = { x: event.clientX, y: event.clientY };
  canvas.setPointerCapture?.(event.pointerId);
});
canvas.addEventListener("pointermove", (event) => {
  const bounds = canvas.getBoundingClientRect();
  if (pointerDrag) {
    const dx = event.clientX - pointerDrag.x, dy = event.clientY - pointerDrag.y;
    pointerDrag = { x: event.clientX, y: event.clientY };
    cameraYaw = Math.max(-0.85, Math.min(0.85, cameraYaw - dx * 0.004));
    cameraAimY = Math.max(0.8, Math.min(2.4, cameraAimY + dy * 0.003));
    applyCameraFraming();
  } else if (bounds.width > 0 && bounds.height > 0) {
    facialEngine?.setPointerTarget(((event.clientX - bounds.left) / bounds.width) * 2 - 1, 1 - ((event.clientY - bounds.top) / bounds.height) * 2);
  }
});
canvas.addEventListener("pointerup", () => { pointerDrag = null; });
canvas.addEventListener("pointercancel", () => { pointerDrag = null; });
window.Lumi3D = {
  setEmotion, setTalking, setBehaviorState, applyBehaviorCommand,
  setLipSyncText, setLipSyncProgress, setPerformanceProfile, setCameraFraming,
  loadVRM, loadModel, resetAvatar
};
createAvatar();
resize();
applyCameraFraming();
window.addEventListener("resize", resize);
requestAnimationFrame(animate);
setPerformanceProfile(performanceProfile);
loading.remove();
