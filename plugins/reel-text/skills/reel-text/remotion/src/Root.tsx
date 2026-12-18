import { Composition } from "remotion";
import { Doodle, type DoodleProps, FRAMES } from "./Doodle";
import { Overlay, type OverlayProps } from "./Overlay";

const example: OverlayProps = {
  duration: 4, fps: 30, font: "", colors: { text: "#ffffff", highlight: "#ffd400", shadow: "rgba(0,0,0,0.55)" },
  captions: [{ text: "Monday never comes", start: 0.2, end: 2, words: true, highlight: ["never"] }],
  titles: [], endCard: null,
};

const doodle: DoodleProps = {
  duration: 4, fps: 30, background: "#FBF9F4", ink: "#141414", accent: "#B5332E", strokeWidth: 7, wobble: 1,
  font: "", audio: "",
  draws: [
    { shape: "bulb", box: [290, 420, 500, 500], start: 0.2, dur: 1.4 },
    { shape: "underline", box: [240, 1060, 600, 80], start: 2.4, dur: 0.6, color: "accent" },
  ],
  writes: [{ text: "One idea", box: [140, 960, 800, 110], start: 1.6, dur: 0.8, size: 96, align: "center" }],
};

const fromProps = ({ props }: { props: { duration: number; fps: number } }) => ({
  fps: props.fps,
  durationInFrames: Math.max(1, Math.round(props.duration * props.fps)),
});

// A doodle takes its frame size from its format: 1080x1920 (reel) or 1920x1080 (wide).
const doodleFrame = ({ props }: { props: DoodleProps }) => {
  const f = FRAMES[props.format ?? "reel"];
  return { ...fromProps({ props }), width: f.width, height: f.height };
};

export const Root: React.FC = () => (
  <>
    <Composition id="Overlay" component={Overlay} width={1080} height={1920} fps={30} durationInFrames={120}
      defaultProps={example} calculateMetadata={fromProps} />
    <Composition id="Doodle" component={Doodle} width={1080} height={1920} fps={30} durationInFrames={120}
      defaultProps={doodle} calculateMetadata={doodleFrame} />
  </>
);
