import { AbsoluteFill, Easing, Html5Audio, interpolate, random, Sequence, spring, staticFile, useCurrentFrame,
  useVideoConfig } from "remotion";
import { SHAPES, VIEWBOX } from "./shapes";
import { type TypeSpec, typeStyle } from "./type";

// A doodle explainer: line drawings that draw themselves stroke by stroke, timed to a voice track.
// Every item sits in a box [x, y, w, h] on the frame: 1080x1920, or 1920x1080 with format "wide". The check keeps boxes in the safe zone.
// Motion (all optional): an entrance per item, a camera that pushes and pans, shakes, and sounds.

export type Draw = {
  shape?: string;          // a name from shapes.ts, or
  d?: string[];            // your own strokes: SVG path data, each starts with an absolute M
  viewBox?: [number, number, number, number]; // the strokes' own space; shapes use 0 0 100 100
  box: [number, number, number, number];
  start: number; dur: number; end?: number;   // seconds; the item fades out at end
  color?: string; width?: number;             // width in output pixels
  fill?: string;           // fills the first stroke (a sticky note); it fades in while that stroke draws
  enter?: "draw" | "pop";  // pop: the drawing springs up from its centre while it draws
  sound?: string;          // a sound file that plays at start
};
export type Write = {
  text: string; box: [number, number, number, number];
  start: number; dur: number; end?: number;
  size?: number; color?: string; italic?: boolean; align?: "left" | "center";
  weight?: number;         // overrides type.weight for this write
  enter?: "write" | "pop" | "slide" | "scale"; // write: left to right; pop: springs up; slide: rises in; scale: lands from big
  sound?: string;
};
// The camera centres the point [x, y] of the page and zooms by `zoom`, moving there in `dur` seconds from `at`.
// No camera keys = a still camera on the whole page.
export type CameraKey = { at: number; dur?: number; zoom: number; x?: number; y?: number };
export type Shake = { at: number; dur: number; px: number };
export type Sound = { src: string; at: number; volume?: number };
export type DoodleProps = {
  duration: number; fps: number;
  background: string;      // a colour, or "transparent" for an overlay
  ink: string; accent: string;
  strokeWidth: number;     // default line width in output pixels
  wobble: number;          // 0 = clean lines, 1 to 3 = hand-drawn jitter that boils
  font: string;            // a font file for written words, or empty
  type?: TypeSpec;         // a system font for written words when font is empty; default Georgia
  audio: string;           // the voice file, or empty
  draws: Draw[]; writes: Write[];
  camera?: CameraKey[]; shakes?: Shake[]; sounds?: Sound[];
  format?: "reel" | "wide"; // reel: 1080x1920 (default). wide: 1920x1080
};

// The safe zone of each frame. Reel: what Instagram's buttons leave free. Wide: a 5% title-safe margin.
export const FRAMES = {
  reel: { width: 1080, height: 1920, x0: 65, y0: 270, x1: 850, y1: 1250 },
  wide: { width: 1920, height: 1080, x0: 96, y0: 54, x1: 1824, y1: 1026 },
} as const;

// The middle of the safe zone: the camera's rest point.
export function centerOf(format: DoodleProps["format"]) {
  const f = FRAMES[format ?? "reel"];
  return { x: (f.x0 + f.x1) / 2, y: (f.y0 + f.y1) / 2 };
}

const FAMILY = "DoodleText";
const FADE = 0.25; // seconds to fade an item out at its end
const CAMERA_DUR = 0.8;
const SFX_VOLUME = 0.6;
// A pop that overshoots a little and settles: lively, not rubbery.
const POP = { damping: 11, stiffness: 170, mass: 0.6 };

function life(t: number, start: number, dur: number, end?: number) {
  const p = interpolate(t, [start, start + dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.sin) });
  const o = end === undefined ? 1 : interpolate(t, [end - FADE, end], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return { p, o, shown: t >= start && o > 0 };
}

function pop(frame: number, fps: number, start: number) {
  return spring({ frame: frame - Math.round(start * fps), fps, config: POP });
}

// "ink" and "accent" name your brand colours, so a new look changes one place, not every item.
function paint(c: string | undefined, props: DoodleProps) {
  if (!c || c === "ink") return props.ink;
  return c === "accent" ? props.accent : c;
}

function strokesOf(d: Draw): { strokes: string[]; vb: [number, number, number, number] } {
  if (d.shape) {
    const s = SHAPES[d.shape];
    return { strokes: s ?? [], vb: VIEWBOX[d.shape] ?? [0, 0, 100, 100] };
  }
  return { strokes: d.d ?? [], vb: d.viewBox ?? [0, 0, 100, 100] };
}

// Where the camera is at time t: each key eases from the state before it to its own zoom and point.
export function cameraAt(keys: CameraKey[] | undefined, t: number, c: { x: number; y: number }) {
  let s = { zoom: 1, x: c.x, y: c.y };
  for (const k of [...(keys ?? [])].sort((a, b) => a.at - b.at)) {
    if (t < k.at) break;
    const q = interpolate(t, [k.at, k.at + (k.dur ?? CAMERA_DUR)], [0, 1], { extrapolateLeft: "clamp",
      extrapolateRight: "clamp", easing: Easing.bezier(0.65, 0, 0.35, 1) });
    s = { zoom: s.zoom + (k.zoom - s.zoom) * q, x: s.x + ((k.x ?? c.x) - s.x) * q,
      y: s.y + ((k.y ?? c.y) - s.y) * q };
  }
  return s;
}

function shakeAt(shakes: Shake[] | undefined, frame: number, fps: number) {
  let dx = 0, dy = 0;
  const t = frame / fps;
  for (const [i, s] of (shakes ?? []).entries()) {
    if (t < s.at || t > s.at + s.dur) continue;
    const left = 1 - (t - s.at) / s.dur; // dies away
    dx += (random(`sx-${i}-${frame}`) * 2 - 1) * s.px * left;
    dy += (random(`sy-${i}-${frame}`) * 2 - 1) * s.px * left;
  }
  return { dx, dy };
}

const Drawing: React.FC<{ d: Draw; t: number; frame: number; fps: number; props: DoodleProps; i: number; seed: number }> =
  ({ d, t, frame, fps, props, i, seed }) => {
  const { p, o, shown } = life(t, d.start, d.dur, d.end);
  if (!shown) return null;
  const { strokes, vb } = strokesOf(d);
  const [x, y, w, h] = d.box;
  // Keep the line width and the jitter the same in pixels whatever the box size.
  const scale = Math.min(w / vb[2], h / vb[3]);
  const width = (d.width ?? props.strokeWidth) / scale;
  const n = strokes.length;
  const id = `wobble-${i}`;
  const m = vb[2] * 0.2; // room around the box so the jitter is never cut off
  const grow = d.enter === "pop" ? pop(frame, fps, d.start) : 1;
  return (
    <svg style={{ position: "absolute", left: x, top: y, width: w, height: h, overflow: "visible", opacity: o,
      transform: `scale(${grow})`, transformOrigin: "50% 50%" }}
      viewBox={vb.join(" ")} preserveAspectRatio="xMidYMid meet">
      {props.wobble > 0 ? (
        <filter id={id} filterUnits="userSpaceOnUse" x={vb[0] - m} y={vb[1] - m} width={vb[2] + 2 * m} height={vb[3] + 2 * m}>
          <feTurbulence type="fractalNoise" baseFrequency={0.008 * scale} numOctaves={1} seed={seed} />
          <feDisplacementMap in="SourceGraphic" scale={(props.wobble * 3) / scale} />
        </filter>
      ) : null}
      <g filter={props.wobble > 0 ? `url(#${id})` : undefined}>
        {d.fill && n > 0 ? (
          <path d={strokes[0]} fill={paint(d.fill, props)} stroke="none" opacity={Math.min(1, p * n)} />
        ) : null}
        {strokes.map((s, k) => {
          // Strokes draw one after another, each in an equal share of the item's time.
          const q = Math.min(1, Math.max(0, p * n - k));
          if (q <= 0) return null;
          return (
            <path key={`${i}-${k}`} d={s} pathLength={1} fill="none" stroke={paint(d.color, props)}
              strokeWidth={width} strokeLinecap="round" strokeLinejoin="round"
              strokeDasharray="1 1" strokeDashoffset={1 - q} />
          );
        })}
      </g>
    </svg>
  );
};

// How a write comes in. "write" opens a clip left to right, as if written by hand.
function entrance(w: Write, p: number, frame: number, fps: number): React.CSSProperties {
  const origin = w.align === "center" ? "50% 50%" : "0% 50%";
  switch (w.enter) {
    case "pop": {
      const s = pop(frame, fps, w.start);
      return { transform: `scale(${s})`, transformOrigin: origin };
    }
    case "slide": {
      const s = spring({ frame: frame - Math.round(w.start * fps), fps, config: { damping: 18, stiffness: 140 } });
      return { transform: `translateY(${(1 - s) * 80}px)`, opacity: Math.min(1, s * 1.5) };
    }
    case "scale": {
      const s = spring({ frame: frame - Math.round(w.start * fps), fps, config: { damping: 14, stiffness: 200 } });
      // Lands from 1.3x: a punch, small enough that a full-width line does not leave the frame.
      return { transform: `scale(${1.3 - 0.3 * s})`, transformOrigin: origin, opacity: Math.min(1, s * 2) };
    }
    default:
      return { clipPath: `inset(0 ${(1 - p) * 100}% 0 0)` };
  }
}

const Writing: React.FC<{ w: Write; t: number; frame: number; fps: number; props: DoodleProps }> =
  ({ w, t, frame, fps, props }) => {
  const { p, o, shown } = life(t, w.start, w.dur, w.end);
  if (!shown) return null;
  const [x, y, bw, bh] = w.box;
  const move = entrance(w, p, frame, fps);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: bw, height: bh,
      fontSize: w.size ?? 64, lineHeight: 1.15,
      color: paint(w.color, props), fontStyle: w.italic ? "italic" : "normal", textAlign: w.align ?? "left",
      ...(props.font ? { fontFamily: FAMILY, fontWeight: w.weight ?? 400 }
        : typeStyle(props.type, "Georgia, 'Times New Roman', serif", 400)),
      ...(w.weight ? { fontWeight: w.weight } : {}),
      ...move, opacity: o * ((move.opacity as number | undefined) ?? 1) }}>
      {w.text}
    </div>
  );
};

// Every sound: the top-level list plus each item's own sound at its start.
function soundsOf(props: DoodleProps): Sound[] {
  const own = [...props.draws, ...props.writes].filter((it) => it.sound)
    .map((it) => ({ src: it.sound as string, at: it.start }));
  return [...(props.sounds ?? []), ...own];
}

export const Doodle: React.FC<DoodleProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  // The jitter changes 8 times a second, like a hand-drawn cartoon that "boils".
  const step = Math.floor(frame / Math.max(1, Math.round(fps / 8))) % 3;
  const seed = Math.floor(random(`boil-${step}`) * 100);
  const font = props.font ? `@font-face{font-family:${FAMILY};src:url(${staticFile(props.font)})}` : "";
  const center = centerOf(props.format);
  const cam = cameraAt(props.camera, t, center);
  const { dx, dy } = shakeAt(props.shakes, frame, fps);
  // Put page point (cam.x, cam.y) at the rest point, zoomed by cam.zoom.
  const view = `translate(${center.x + dx}px, ${center.y + dy}px) scale(${cam.zoom}) translate(${-cam.x}px, ${-cam.y}px)`;
  return (
    <AbsoluteFill style={{ backgroundColor: props.background === "transparent" ? undefined : props.background }}>
      {font ? <style>{font}</style> : null}
      <AbsoluteFill style={{ transform: view, transformOrigin: "0 0" }}>
        {props.draws.map((d, i) => <Drawing key={i} d={d} t={t} frame={frame} fps={fps} props={props} i={i} seed={seed} />)}
        {props.writes.map((w, i) => <Writing key={i} w={w} t={t} frame={frame} fps={fps} props={props} />)}
      </AbsoluteFill>
      {props.audio ? <Html5Audio src={staticFile(props.audio)} /> : null}
      {soundsOf(props).map((s, i) => (
        <Sequence key={`sfx-${i}`} from={Math.round(s.at * fps)} layout="none">
          <Html5Audio src={staticFile(s.src)} volume={s.volume ?? SFX_VOLUME} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
