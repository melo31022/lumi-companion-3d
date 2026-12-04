const EMOTION_ALIASES = {
  happy: ["happy", "smile", "mouthsmile", "fclmthsmile"],
  sad: ["sad", "frown", "mouthfrown", "fclmthsad"],
  angry: ["angry", "browdown", "browinnerdown"],
  surprised: ["surprised", "browinnerup", "browouterup"],
  thinking: ["browinnerup", "browouterup"]
};
const BLINK_ALIASES = new Set(["blink", "eyeblink", "eyeclose", "eyesclosed", "fcldeyeclose"]);
const normalize = (value) => String(value || "").toLowerCase().replace(/[^a-z0-9]/g, "");

function findEye(root, aliases) {
  let result = null;
  root.traverse((node) => {
    if (result || !(node.isBone || node.type === "Bone")) return;
    const name = normalize(node.name).replace(/^mixamorig/, "");
    if (aliases.includes(name)) result = node;
  });
  return result;
}

export class FacialEngine {
  constructor(THREE, root, vrm = null) {
    this.THREE = THREE;
    this.manager = vrm?.expressionManager || null;
    try {
      this.leftEye = vrm?.humanoid?.getNormalizedBoneNode?.("leftEye") || null;
      this.rightEye = vrm?.humanoid?.getNormalizedBoneNode?.("rightEye") || null;
    } catch (_) { this.leftEye = null; this.rightEye = null; }
    this.leftEye ||= findEye(root, ["lefteye", "eyel"]);
    this.rightEye ||= findEye(root, ["righteye", "eyer"]);
    this.eyeDeltas = new Map();
    this.morphs = {};
    this.blinks = [];
    this.targets = { happy: 0, sad: 0, angry: 0, surprised: 0, thinking: 0 };
    this.current = { happy: 0, sad: 0, angry: 0, surprised: 0, thinking: 0 };
    this.pointer = { x: 0, y: 0 };
    this.nextBlink = performance.now() + 1800 + Math.random() * 2600;
    this.blinkStart = 0;
    this.blinkDuration = 125;

    root.traverse((node) => {
      if (!node.isMesh || !node.morphTargetDictionary || !node.morphTargetInfluences) return;
      for (const [name, index] of Object.entries(node.morphTargetDictionary)) {
        const key = normalize(name);
        const item = { mesh: node, index, base: Number(node.morphTargetInfluences[index] || 0) };
        if (BLINK_ALIASES.has(key)) this.blinks.push(item);
        for (const [emotion, aliases] of Object.entries(EMOTION_ALIASES)) {
          if (aliases.includes(key)) {
            this.morphs[emotion] ||= [];
            this.morphs[emotion].push(item);
          }
        }
      }
    });
  }

  setEmotion(value) {
    const allowed = ["neutral", "happy", "sad", "angry", "surprised", "thinking"];
    const emotion = allowed.includes(value) ? value : "neutral";
    for (const key of Object.keys(this.targets)) this.targets[key] = key === emotion ? (emotion === "thinking" ? 0.42 : 0.72) : 0;
  }

  setPointerTarget(x, y) {
    this.pointer.x = Math.max(-1, Math.min(1, Number(x) || 0));
    this.pointer.y = Math.max(-1, Math.min(1, Number(y) || 0));
  }

  beginFrame() {
    for (const [node, delta] of this.eyeDeltas) node.quaternion.multiply(delta.clone().invert()).normalize();
    this.eyeDeltas.clear();
  }

  applyEye(node, pitch, yaw) {
    if (!node || (!pitch && !yaw)) return;
    const delta = new this.THREE.Quaternion().setFromEuler(new this.THREE.Euler(pitch, yaw, 0, "XYZ"));
    node.quaternion.multiply(delta).normalize();
    this.eyeDeltas.set(node, delta);
  }

  update(time) {
    const now = Number(time) || performance.now();
    const t = now * 0.001;
    if (!this.blinkStart && now >= this.nextBlink) {
      this.blinkStart = now;
      this.blinkDuration = 95 + Math.random() * 65;
      this.nextBlink = now + 2100 + Math.random() * 3000;
    }
    const progress = this.blinkStart ? (now - this.blinkStart) / this.blinkDuration : 1;
    const blink = this.blinkStart ? Math.sin(Math.PI * Math.min(1, progress)) : 0;
    if (this.blinkStart && progress >= 1) this.blinkStart = 0;

    const yaw = this.pointer.x * 0.18 + Math.sin(t * 0.21) * 0.012;
    const pitch = -this.pointer.y * 0.11 + Math.sin(t * 0.16) * 0.008;
    this.applyEye(this.leftEye, pitch, yaw);
    this.applyEye(this.rightEye, pitch, yaw);

    for (const key of Object.keys(this.current)) {
      this.current[key] += ((this.targets[key] || 0) - this.current[key]) * 0.12;
      const weight = this.current[key];
      for (const item of this.morphs[key] || []) {
        item.mesh.morphTargetInfluences[item.index] = Math.max(0, Math.min(1, item.base + weight));
      }
      if (this.manager?.getExpression?.(key)) {
        try { this.manager.setValue(key, weight); } catch (_) {}
      }
    }
    for (const item of this.blinks) {
      item.mesh.morphTargetInfluences[item.index] = Math.max(0, Math.min(1, item.base + blink));
    }
    if (this.manager?.getExpression?.("blink")) {
      try { this.manager.setValue("blink", blink); } catch (_) {}
    }
  }

  capabilities() {
    return {
      eyes: Boolean(this.leftEye || this.rightEye),
      blink: Boolean(this.blinks.length || this.manager?.getExpression?.("blink")),
      expressions: Object.keys(this.morphs).filter((key) => this.morphs[key]?.length || this.manager?.getExpression?.(key))
    };
  }

  dispose() {
    this.beginFrame();
    this.morphs = {};
    this.blinks = [];
  }
}
