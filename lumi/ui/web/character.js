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
const motionLabel = document.getElementById("model-motion");

const scene = new THREE.Scene();
scene.background = new THREE.Color("#17151d");
scene.fog = new THREE.Fog("#17151d", 8, 18);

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
let mixer = null;
let vrmIdleBones = null;
let genericRig = null;
let avatarIsImported = false;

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
    rightArm: capture("rightUpperArm"),
    jaw: capture("jaw")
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

  root.traverse((node) => {
    if (!node.isMesh || !node.morphTargetDictionary || !node.morphTargetInfluences) return;
    for (const [name, index] of Object.entries(node.morphTargetDictionary)) {
      if (!mouthNames.has(normalizedBoneName(name))) continue;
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
    genericRig = captureGenericRig(root);
    avatarIsImported = true;
    mixer = null;
    scene.add(avatar);

    if (animations.length > 0 && !vrm) {
      mixer = new THREE.AnimationMixer(avatar);
      mixer.clipAction(animations[0]).play();
    }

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
  avatar = null;
  vrm = null;
  vrmIdleBones = null;
  genericRig = null;
  avatarIsImported = false;
  mixer = null;
  errorBox.hidden = true;
  label.textContent = "NENHUM MODELO 3D";
  if (motionLabel) motionLabel.textContent = "IMPORTE UM MODELO PARA COMEÇAR";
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
    const idleBob = 0.018;
    const idleTurn = 0.055;
    avatar.position.y = Math.sin(time * 0.0017) * idleBob;
    avatar.rotation.y = Math.sin(time * 0.00062) * idleTurn;
    avatar.rotation.z = Math.sin(time * 0.0009) * 0.004;
  }

  if (mixer) mixer.update(delta);
  if (avatarIsImported && !vrm) {
    // Use procedural motion when the asset has a rig but no animation clip.
    // Mouth morphs and a jaw bone can still animate while an authored clip plays.
    animateGenericRig(time, !mixer);
  }
  if (vrm) {
    vrm.update(delta);
    animateVrmIdle(time);
    if (vrm.expressionManager) {
      const hasAaExpression =
        typeof vrm.expressionManager.getExpression !== "function" ||
        Boolean(vrm.expressionManager.getExpression("aa"));
      if (hasAaExpression) {
        try {
          vrm.expressionManager.setValue(
            "aa", talking ? 0.45 + Math.abs(Math.sin(time * 0.014)) * 0.35 : 0
          );
        } catch (_) {
          if (genericRig?.hasMouth) animateGenericRig(time, false);
        }
      } else if (genericRig?.hasMouth) {
        animateGenericRig(time, false);
      } else if (vrmIdleBones?.jaw) {
        const jaw = vrmIdleBones.jaw;
        jaw.node.rotation.x = jaw.x + (talking ? 0.12 + Math.abs(Math.sin(time * 0.014)) * 0.08 : 0);
      }
    } else if (genericRig?.hasMouth) {
      animateGenericRig(time, false);
    } else if (vrmIdleBones?.jaw) {
      const jaw = vrmIdleBones.jaw;
      jaw.node.rotation.x = jaw.x + (talking ? 0.12 + Math.abs(Math.sin(time * 0.014)) * 0.08 : 0);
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
