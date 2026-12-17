// A cycle starts at the right heel strike. A limp lengthens one support phase.
// Match both heels while mixing clips with different stance times.
const leftHeel = { Walk: .5, Run: .5, LimpLeft: .575, LimpRight: .425 };

// Map a loop to alternating right/left footfalls. Keep the whole step
// number through blends so a late switch cannot jump back to stride one.
function stepAt(phase, marks) {
  const loops = Math.floor(phase), t = phase - loops;
  let i = 0;
  while (i < marks.length - 2 && t >= marks[i+1]) i++;
  return loops * (marks.length - 1) + i + (t - marks[i]) / (marks[i+1] - marks[i]);
}

function phaseAt(step, marks) {
  const i = Math.floor(step), j = i % (marks.length - 1);
  return Math.floor(i / (marks.length - 1)) + marks[j] + (step - i) * (marks[j+1] - marks[j]);
}

export function transfer(phase, from, to) {
  return phaseAt(stepAt(phase, [0, leftHeel[from], 1]), [0, leftHeel[to], 1]);
}

export function poseFactor(name, stride) {
  return name === "Run" && stride > 1 ? 1 + .2 * (stride - 1) : stride;
}

// Keep ground travel linear. During contact the sampled clip advances
// faster, then both feet have more time off the floor before the next step.
export function runPhase(phase, stride) {
  if (stride <= 1) return phase;
  const rate = stride / poseFactor("Run", stride);
  const start = Math.floor(phase * 2) / 2;
  const u = phase - start;
  const release = .36 / rate;
  const t = Math.max(0, (u - release) / (.5 - release));
  // Ramp into a steady recovery speed. A single cubic over the whole
  // flight nearly freezes the pose at the midpoint of a long stride.
  const eased = t < .2 ? t*t/.32 : t > .8 ? 1-(1-t)*(1-t)/.32 : (t-.1)/.8;
  return start + u * rate + .5 * (1 - rate) * eased;
}

export class Stride {
  constructor(mixer, clips, strides, contacts = {}) {
    this.origin = 0;
    this.mixer = mixer;
    this.actions = Object.entries(strides).map(([name, length]) => {
      const clip = clips.find(c => c.name === name);
      const variant = /^Limp(Left|Right)[1-9]$/.test(name);
      if (!(clip?.duration > 0 && Number.isFinite(length) && length > 0 && (Object.hasOwn(leftHeel,name) || variant))) {
        throw new Error("Invalid movement clip " + name);
      }
      const marks = contacts[name] ?? (variant ? null : [0, leftHeel[name], 1]);
      if (!Array.isArray(marks) || marks.length < 3 || marks.length % 2 !== 1 ||
          marks[0] !== 0 || marks.at(-1) !== 1 ||
          marks.some((t, i) => !Number.isFinite(t) || (i && t <= marks[i-1]))) {
        throw new Error("Invalid heel contacts for " + name);
      }
      const action = mixer.clipAction(clip);
      action.paused = true;
      action.setEffectiveWeight(0).play();
      return {name, length, action, marks, duration: clip.duration};
    });
  }

  select(name, phase, blend) {
    const previous = this.current;
    this.current = this.actions.find(c => c.name === name);
    if (!this.current) throw new Error("Missing movement clip " + name);
    if (previous) {
      const step = this.origin + stepAt(phase, previous.marks);
      const count = this.current.marks.length - 1;
      this.origin = Math.floor(step / count) * count;
      // An explicitly scrubbed end frame is the end of this cycle.
      if (phase === 1 && step === this.origin) this.origin -= count;
      phase = phaseAt(step - this.origin, this.current.marks);
    } else this.distance = this.current.length * phase;
    // Preserve the actual mix when the user switches again mid-transition.
    this.weights = this.actions.map(c => c.action.getEffectiveWeight());
    this.fade = previous && blend ? 0 : 1;
    return this.phase = phase;
  }

  pose(phase, speed, playing, elapsed, stride = 1) {
    const active = this.current;
    const advance = playing ? speed * elapsed / active.duration : 0;
    const frame = phase + advance;
    const delta = frame - this.phase;
    const start = this.origin + stepAt(phase, active.marks);
    const end = this.origin + stepAt(frame, active.marks);
    if (playing) this.origin += Math.floor(frame) * (active.marks.length - 1);
    this.phase = playing ? frame % 1 : frame;
    this.fade = playing ? Math.min(1, this.fade + elapsed / .18) : 1;
    const f = this.fade * this.fade * (3 - 2 * this.fade);
    for (const [i, clip] of this.actions.entries()) {
      const weight = this.weights[i] * (1 - f) + (clip === active ? f : 0);
      clip.action.setEffectiveWeight(weight);
      const t = phaseAt(end, clip.marks);
      const clock = clip === active ? this.phase : t % 1;
      clip.action.time = (clip.name === "Run" ? runPhase(clock, stride) : clock) * clip.duration;
      if (weight) {
        // Account for toe-off timing during a transition. Keep the floor
        // continuous when looping, and reversible during manual scrubbing.
        const step = clip === active || !playing ? delta : t - phaseAt(start, clip.marks);
        const scale = clip.name === "Walk" || clip.name === "Run" ? stride : 1;
        this.distance += weight * clip.length * step * scale;
      }
    }
    this.mixer.update(0);
    return this.phase;
  }
}
