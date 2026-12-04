const PATTERNS = {
  head: [/^head$/, /headbone$/], neck: [/^neck$/, /neck[0-9]+$/],
  spine: [/^upperchest$/, /^chest$/, /^spine[0-9]*$/],
  leftShoulder: [/^leftshoulder$/, /^shoulderl$/], rightShoulder: [/^rightshoulder$/, /^shoulderr$/],
  leftArm: [/^leftupperarm$/, /^leftarm$/, /^upperarml$/, /^arml$/],
  rightArm: [/^rightupperarm$/, /^rightarm$/, /^upperarmr$/, /^armr$/],
  leftLowerArm: [/^leftlowerarm$/, /^leftforearm$/, /^forearml$/],
  rightLowerArm: [/^rightlowerarm$/, /^rightforearm$/, /^forearmr$/],
  leftHand: [/^lefthand$/, /^handl$/], rightHand: [/^righthand$/, /^handr$/],
  leftEye: [/^lefteye$/, /^eyel$/], rightEye: [/^righteye$/, /^eyer$/],
  leftLeg: [/^leftupperleg$/, /^leftupleg$/, /^leftthigh$/, /^leftleg$/],
  rightLeg: [/^rightupperleg$/, /^rightupleg$/, /^rightthigh$/, /^rightleg$/]
};

function normalizeName(value) {
  return String(value || "").toLowerCase().replace(/[^a-z0-9]/g, "")
    .replace(/^mixamorig/, "").replace(/^armature/, "");
}

function findBone(root, patterns) {
  const list = [];
  root.traverse((node) => {
    if (node.isBone || node.type === "Bone") list.push({ node, name: normalizeName(node.name) });
  });
  for (const pattern of patterns) {
    const match = list.find((entry) => pattern.test(entry.name));
    if (match) return match.node;
  }
  return null;
}

export class CharacterMotionEngine {
  constructor(THREE, root, vrm = null) {
    this.THREE = THREE;
    this.bones = {};
    this.applied = new Map();
    this.lastTime = 0;
    this.idleAction = null;
    this.nextIdleAt = performance.now() + 12000 + Math.random() * 19000;
    const humanoid = vrm?.humanoid;
    for (const [role, patterns] of Object.entries(PATTERNS)) {
      const normalizedRole = {
        leftArm: "leftUpperArm", rightArm: "rightUpperArm",
        leftLowerArm: "leftLowerArm", rightLowerArm: "rightLowerArm",
        leftLeg: "leftUpperLeg", rightLeg: "rightUpperLeg"
      }[role] || role;
      let node = null;
      try { node = humanoid?.getNormalizedBoneNode?.(normalizedRole) || null; } catch (_) {}
      this.bones[role] = node || findBone(root, patterns);
    }
    this.features = {
      head: Boolean(this.bones.head), eyes: Boolean(this.bones.leftEye || this.bones.rightEye),
      arms: Boolean(this.bones.leftArm || this.bones.rightArm),
      hands: Boolean(this.bones.leftHand || this.bones.rightHand),
      legs: Boolean(this.bones.leftLeg || this.bones.rightLeg),
      fullBody: Boolean(this.bones.head && this.bones.spine && this.bones.leftArm && this.bones.rightArm)
    };
  }

  beginFrame() {
    for (const [node, delta] of this.applied) node.quaternion.multiply(delta.clone().invert()).normalize();
    this.applied.clear();
  }

  add(offsets, role, x = 0, y = 0, z = 0) {
    const node = this.bones[role];
    if (!node || (!x && !y && !z)) return;
    const value = offsets.get(node) || [0, 0, 0];
    value[0] += x; value[1] += y; value[2] += z;
    offsets.set(node, value);
  }

  commit(offsets) {
    for (const [node, value] of offsets) {
      const delta = new this.THREE.Quaternion().setFromEuler(
        new this.THREE.Euler(value[0], value[1], value[2], "XYZ")
      );
      node.quaternion.multiply(delta).normalize();
      this.applied.set(node, delta);
    }
  }

  scheduleIdleAction(time) {
    if (time < this.nextIdleAt) return;
    const choices = [
      { gaze: "away", head: "tilt_left" },
      { gaze: "left", head: "neutral" },
      { gaze: "right", head: "tilt_right" },
      { gaze: "down", head: "neutral" },
      { gaze: "user", head: "neutral", gesture: "small_wave" }
    ];
    this.idleAction = {
      ...choices[Math.floor(Math.random() * choices.length)],
      started: time, duration: 1400 + Math.random() * 1800,
      intensity: 0.13 + Math.random() * 0.12
    };
    this.nextIdleAt = time + 12000 + Math.random() * 19000;
  }

  update(time, state = "idle", command = {}, commandWeight = 0, emotion = "neutral") {
    const offsets = new Map();
    const t = time * 0.001;
    if (state === "idle" && commandWeight < 0.01) this.scheduleIdleAction(time);
    let localWeight = 0;
    if (this.idleAction) {
      const p = (time - this.idleAction.started) / this.idleAction.duration;
      if (p >= 1) this.idleAction = null;
      else if (p >= 0) localWeight = this.idleAction.intensity * Math.sin(Math.PI * p);
    }
    const cue = commandWeight > 0.01 ? command : (this.idleAction || {});
    const weight = commandWeight > 0.01 ? commandWeight : localWeight;
    const breath = Math.sin(t * 1.55);
    const sway = Math.sin(t * 0.53 + 0.8);
    const attentive = state === "listening" ? 1 : 0;
    const thinking = state === "thinking" || emotion === "thinking" ? 1 : 0;
    const sad = emotion === "sad" ? 1 : 0;
    const gaze = cue.gaze || "user";
    const yaw = { user: 0, left: -0.12, right: 0.12, down: 0.02, away: Math.sin(t * 0.75) * 0.13 }[gaze] || 0;
    const pitch = gaze === "down" ? 0.075 : 0;
    const head = cue.head || "neutral";
    const tilt = head === "tilt_left" ? 0.09 : head === "tilt_right" ? -0.09 : 0;
    const nod = head === "nod_yes" ? Math.sin(t * 7) * 0.07 : head === "nod_no" ? Math.sin(t * 5) * 0.055 : 0;
    const posture = cue.posture || (attentive ? "attentive" : thinking ? "thinking" : "relaxed");
    const lean = { relaxed: 0, attentive: -0.035, thinking: 0.022, upright: -0.018 }[posture] || 0;
    const speechMotion = state === "speaking" ? 0.035 + Math.max(0, Math.sin(t * 2.6)) * 0.035 : 0;

    this.add(offsets, "head", Math.sin(t * 0.72) * 0.018 - attentive * 0.025 + thinking * 0.018 + nod * weight + pitch * weight,
      sway * 0.025 + yaw * weight, Math.sin(t * 0.47) * 0.009 + tilt * weight);
    this.add(offsets, "neck", breath * 0.007 + lean * 0.25, sway * 0.006, 0);
    this.add(offsets, "spine", breath * 0.012 + lean + sad * 0.012, sway * 0.012, 0);
    this.add(offsets, "leftShoulder", breath * 0.009, 0, -0.008);
    this.add(offsets, "rightShoulder", breath * 0.009, 0, 0.008);
    this.add(offsets, "leftArm", 0, 0, -0.012 - speechMotion * 0.25);
    this.add(offsets, "rightArm", 0, 0, 0.012 + speechMotion);
    this.add(offsets, "leftLeg", Math.sin(t * 0.91) * 0.004, 0, 0);
    this.add(offsets, "rightLeg", Math.sin(t * 0.91 + 1.2) * 0.004, 0, 0);

    const g = weight;
    switch (cue.gesture || "none") {
      case "explain":
        this.add(offsets, "rightArm", -0.12*g, 0, 0.24*g);
        this.add(offsets, "rightLowerArm", -0.18*g, 0, 0.14*g);
        this.add(offsets, "leftArm", -0.035*g, 0, -0.08*g); break;
      case "small_wave":
        this.add(offsets, "rightArm", -0.12*g, 0, 0.34*g);
        this.add(offsets, "rightLowerArm", -0.24*g, 0, 0.28*g);
        this.add(offsets, "rightHand", 0, Math.sin(t*8)*0.18*g, 0.08*g); break;
      case "thinking":
        this.add(offsets, "rightArm", 0.08*g, 0, 0.15*g);
        this.add(offsets, "rightLowerArm", -0.14*g, 0, 0.2*g); break;
      case "shrug":
        this.add(offsets, "leftArm", 0, 0, -0.18*g);
        this.add(offsets, "rightArm", 0, 0, 0.18*g);
        this.add(offsets, "leftShoulder", 0, 0, -0.05*g);
        this.add(offsets, "rightShoulder", 0, 0, 0.05*g); break;
      case "open_hands":
        this.add(offsets, "leftArm", -0.06*g, 0, -0.25*g);
        this.add(offsets, "rightArm", -0.06*g, 0, 0.25*g);
        this.add(offsets, "leftLowerArm", -0.08*g, 0, -0.08*g);
        this.add(offsets, "rightLowerArm", -0.08*g, 0, 0.08*g); break;
      case "agreement":
        this.add(offsets, "rightArm", -0.035*g, 0, 0.12*g);
        this.add(offsets, "rightLowerArm", -0.06*g, 0, 0.08*g); break;
    }
    this.add(offsets, "leftEye", pitch*weight*0.6, yaw*weight*0.7, 0);
    this.add(offsets, "rightEye", pitch*weight*0.6, yaw*weight*0.7, 0);
    this.commit(offsets);
    return this.features;
  }

  dispose() {
    this.beginFrame();
    this.idleAction = null;
    this.bones = {};
  }
}
