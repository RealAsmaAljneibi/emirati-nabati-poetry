// Turns the engine's letter-state string ("/" moving, "0" still, in reading order) into the short and long beats of the expert's
// notation (ب short, – long) and plays them. A moving letter followed by a still letter is one long beat; a moving letter alone is a
// short beat; a still letter with no moving letter before it lengthens the beat before it. The UI never computes the states itself.

export type Beat = "short" | "long";

export function beatsOf(states: string): Beat[] {
  const out: Beat[] = [];
  for (let i = 0; i < states.length; i++) {
    const c = states[i];
    if (c === "/") {
      if (states[i + 1] === "0") {
        out.push("long");
        i++;
      } else out.push("short");
    } else if (c === "0" && out.length) out[out.length - 1] = "long";
  }
  return out;
}

export const beatGlyph = (b: Beat) => (b === "short" ? "ب" : "–");

const SHORT_S = 0.22;
const LONG_S = 0.44;

/** Seconds from the start at which each beat sounds. */
export function beatTimes(beats: Beat[]): number[] {
  const t: number[] = [];
  let at = 0;
  for (const b of beats) {
    t.push(at);
    at += b === "short" ? SHORT_S : LONG_S;
  }
  return t;
}

let ctx: AudioContext | null = null;

/** Plays the beats: a light tap for a short beat, a deeper, longer stroke for a long beat. Starts only from a click. */
export function playBeats(beats: Beat[], onBeat?: (i: number | null) => void): () => void {
  const AC = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!AC) return () => undefined;
  ctx = ctx ?? new AC();
  const c = ctx;
  void c.resume();
  const t0 = c.currentTime + 0.05;
  const times = beatTimes(beats);
  beats.forEach((b, i) => {
    const osc = c.createOscillator();
    const gain = c.createGain();
    const at = t0 + times[i];
    const dur = b === "short" ? 0.12 : 0.34;
    // Both beats stay above ~250 Hz so laptop and phone speakers play them; the long beat is lower and longer.
    osc.type = "triangle";
    osc.frequency.setValueAtTime(b === "short" ? 880 : 330, at);
    if (b === "long") osc.frequency.exponentialRampToValueAtTime(262, at + dur);
    gain.gain.setValueAtTime(0.0001, at);
    gain.gain.exponentialRampToValueAtTime(b === "short" ? 0.35 : 0.6, at + 0.01);
    gain.gain.exponentialRampToValueAtTime(0.0001, at + dur);
    osc.connect(gain).connect(c.destination);
    osc.start(at);
    osc.stop(at + dur + 0.02);
  });
  const timers = beats.map((_, i) => window.setTimeout(() => onBeat?.(i), (times[i] + 0.05) * 1000));
  const total = (times.length ? times[times.length - 1] : 0) + LONG_S + 0.05;
  timers.push(window.setTimeout(() => onBeat?.(null), total * 1000));
  return () => {
    timers.forEach((t) => window.clearTimeout(t));
    onBeat?.(null);
  };
}
