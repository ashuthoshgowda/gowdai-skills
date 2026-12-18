import { AbsoluteFill, Easing, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { type TypeSpec, typeStyle } from "./type";

// Instagram covers the top 270 px, the bottom 670 px and the right 230 px of a 1080x1920 frame.
export const SAFE = { top: 270, bottom: 670, left: 65, right: 230 };

export type Caption = { text: string; start: number; end: number; words?: boolean; highlight?: string[] };
export type Title = { text: string; start: number; end: number };
export type EndCard = { title: string; sub?: string; start: number } | null;
export type OverlayProps = {
  duration: number; fps: number; font: string;
  type?: TypeSpec; // a system font by name when font is empty; default Helvetica Neue 800
  colors: { text: string; highlight: string; shadow: string; block?: string };
  captions: Caption[]; titles: Title[]; endCard: EndCard;
  // "plain": centred text with a shadow (default). "blocks": each run of words on an ink block, the
  // highlight word on a highlight block, stacked, hard cuts (no pop).
  style?: "plain" | "blocks";
  align?: "left" | "center"; // blocks only: left at x 60 (default), or centred on x 540
  captionBottom?: number;  // y of the caption's bottom edge; default 1210, at most 1500
  size?: number;           // caption size in px; default 64 plain, 140 blocks
  titleSize?: number;      // title size in px; default 72 plain, 96 blocks
};

const FAMILY = "ReelText";
// Reel text inside x 60 to 940. Centred blocks use x 230 to 850: centre 540, clear of the side buttons.
export const BLOCKS = { left: 60, maxRight: 940, centreLeft: 230, centreRight: 850 };

function norm(w: string) {
  return w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, "");
}

// Runs of plain words share one block; each highlight run gets its own block.
export function runs(text: string, highlight: string[] = []): { words: string[]; hi: boolean; first: number }[] {
  const hl = new Set(highlight.map(norm));
  const out: { words: string[]; hi: boolean; first: number }[] = [];
  text.split(/\s+/).filter(Boolean).forEach((w, i) => {
    const hi = hl.has(norm(w));
    const last = out[out.length - 1];
    if (last && last.hi === hi) last.words.push(w);
    else out.push({ words: [w], hi, first: i });
  });
  return out;
}

const Blocks: React.FC<{ c: Caption; props: OverlayProps }> = ({ c, props }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const total = c.text.split(/\s+/).filter(Boolean).length;
  const per = (c.end - c.start) / total;
  const ink = props.colors.block ?? "#0E0E0E";
  const centre = props.align === "center";
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: centre ? "center" : "flex-start",
      textAlign: centre ? "center" : "left", gap: "0.07em" }}>
      {runs(c.text, c.highlight).map((r, k) => {
        // Words appear one at a time with words: true; the block grows with them.
        const shown = r.words.filter((_, j) => !c.words || t >= c.start + (r.first + j) * per);
        if (!shown.length) return null;
        return (
          // lineHeight 0.86 puts descenders (y, g) on the block edge; .1em more above and below clears them.
          // A block that wraps splits its words evenly, so no word sits alone on the last line.
          <span key={k} style={{ display: "inline-block", padding: ".19em .15em .23em", textWrap: "balance",
            background: r.hi ? props.colors.highlight : ink, color: r.hi ? ink : props.colors.text }}>
            {shown.join(" ")}
          </span>
        );
      })}
    </div>
  );
};

function pop(frame: number, fps: number, start: number) {
  const f = frame - start * fps;
  return interpolate(f, [0, 4, 7], [0.82, 1.06, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic) });
}

const Text: React.FC<{ c: Caption; props: OverlayProps }> = ({ c, props }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const words = c.text.split(/\s+/);
  const per = (c.end - c.start) / words.length;
  const hl = new Set((c.highlight ?? []).map((w) => w.toLowerCase()));
  return (
    <div style={{ transform: `scale(${pop(frame, fps, c.start)})`, textAlign: "center" }}>
      {words.map((w, i) => {
        const on = !c.words || t >= c.start + i * per;
        const key = w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, "");
        return (
          <span key={i} style={{ opacity: on ? 1 : 0, color: hl.has(key) ? props.colors.highlight : props.colors.text }}>
            {w}{i < words.length - 1 ? " " : ""}
          </span>
        );
      })}
    </div>
  );
};

export const Overlay: React.FC<OverlayProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const font = props.font ? `@font-face{font-family:${FAMILY};src:url(${staticFile(props.font)})}` : "";
  const blocks = props.style === "blocks";
  const bottom = 1920 - (props.captionBottom ?? 1920 - SAFE.bottom - 40);
  const base: React.CSSProperties = {
    letterSpacing: "-0.01em",
    ...(props.font ? { fontFamily: FAMILY, fontWeight: 800 } : typeStyle(props.type, "Helvetica Neue, Arial, sans-serif", 800)),
    textShadow: blocks ? "none" : `0 4px 18px ${props.colors.shadow}`, lineHeight: blocks ? 0.86 : 1.08,
  };
  const caption = props.captions.find((c) => t >= c.start && t < c.end);
  const title = props.titles.find((c) => t >= c.start && t < c.end);
  const end = props.endCard && t >= props.endCard.start ? props.endCard : null;
  if (blocks) {
    const at: React.CSSProperties = props.align === "center"
      ? { position: "absolute", left: BLOCKS.centreLeft, width: BLOCKS.centreRight - BLOCKS.centreLeft, textAlign: "center" }
      : { position: "absolute", left: BLOCKS.left, maxWidth: BLOCKS.maxRight - BLOCKS.left };
    return (
      <AbsoluteFill style={base}>
        {font ? <style>{font}</style> : null}
        {/* Titles wrap to 2 lines more often; lineHeight 0.96 keeps a y on line 1 clear of line 2. */}
        {title ? <div style={{ ...at, top: SAFE.top + 20, fontSize: props.titleSize ?? 96, lineHeight: 0.96 }}>
          <Blocks c={title} props={props} /></div> : null}
        {caption && !end ? <div style={{ ...at, bottom, fontSize: props.size ?? 140 }}><Blocks c={caption} props={props} /></div> : null}
        {end ? (
          <div style={{ ...at, top: 800, fontSize: 120 }}>
            <Blocks c={{ text: end.title, start: end.start, end: props.duration }} props={props} />
            {end.sub ? <div style={{ fontSize: 44, marginTop: 24, color: props.colors.text }}>{end.sub}</div> : null}
          </div>
        ) : null}
      </AbsoluteFill>
    );
  }
  const box: React.CSSProperties = { position: "absolute", left: SAFE.left, right: SAFE.right, display: "flex",
    justifyContent: "center" };
  return (
    <AbsoluteFill style={base}>
      {font ? <style>{font}</style> : null}
      {title ? (
        <div style={{ ...box, top: SAFE.top + 20, fontSize: props.titleSize ?? 72 }}>
          <Text c={{ ...title }} props={props} />
        </div>
      ) : null}
      {caption && !end ? (
        <div style={{ ...box, bottom, fontSize: props.size ?? 64 }}>
          <Text c={caption} props={props} />
        </div>
      ) : null}
      {end ? (
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: `0 ${SAFE.right}px 0 ${SAFE.left}px` }}>
          <div style={{ fontSize: 96, textAlign: "center" }}><Text c={{ text: end.title, start: end.start, end: props.duration }} props={props} /></div>
          {end.sub ? <div style={{ fontSize: 44, fontWeight: 600, marginTop: 24, color: props.colors.text, opacity: 0.9 }}>{end.sub}</div> : null}
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
