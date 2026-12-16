// A cycle starts at the right heel strike. A limp lengthens one support phase.
// Match both heels while mixing clips with different stance times.
const leftHeel = { Walk: .5, Run: .5, LimpLeft: .575, LimpRight: .425 };

export function transfer(phase, from, to) {
  const a = leftHeel[from], b = leftHeel[to];
  return phase <= a ? phase * b / a : b + (phase - a) * (1 - b) / (1 - a);
}

export class Stride {
  constructor(mixer, clips, strides) {
    this.mixer = mixer;
    this.actions = Object.entries(strides).map(([name, length]) => {
      const clip = clips.find(c => c.name === name);
      if (!(clip?.duration > 0 && Number.isFinite(length) && length > 0 && name in leftHeel)) {
        throw new Error("Invalid movement clip " + name);
      }
      const action = mixer.clipAction(clip);
      action.paused = true;
      action.setEffectiveWeight(0).play();
      return {name, length, action, duration: clip.duration};
    });
  }

  select(name, phase, blend) {
    const previous = this.current;
    this.current = this.actions.find(c => c.name === name);
    if (!this.current) throw new Error("Missing movement clip " + name);
    if (previous) phase = transfer(phase, previous.name, name);
    else this.distance = this.current.length * phase;
    // Preserve the actual mix when the user switches again mid-transition.
    this.weights = this.actions.map(c => c.action.getEffectiveWeight());
    this.fade = previous && blend ? 0 : 1;
    return this.phase = phase;
  }

  pose(phase, speed, playing, elapsed) {
    const active = this.current;
    const advance = playing ? speed * elapsed / active.duration : 0;
    const frame = phase + advance;
    const delta = frame - this.phase;
    this.phase = playing ? frame % 1 : frame;
    this.fade = playing ? Math.min(1, this.fade + elapsed / .18) : 1;
    const f = this.fade * this.fade * (3 - 2 * this.fade);
    for (const [i, clip] of this.actions.entries()) {
      const weight = this.weights[i] * (1 - f) + (clip === active ? f : 0);
      clip.action.setEffectiveWeight(weight);
      const t = transfer(this.phase, active.name, clip.name);
      clip.action.time = t * clip.duration;
      if (weight) {
        // Account for toe-off timing during a transition. Keep the floor
        // continuous when looping, and reversible during manual scrubbing.
        const start = transfer(phase, active.name, clip.name);
        const step = clip === active || !playing ? delta : t - start + Math.floor(frame);
        this.distance += weight * clip.length * step;
      }
    }
    this.mixer.update(0);
    return this.phase;
  }
}
