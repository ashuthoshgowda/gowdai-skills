// A system font by name: the render runs in Chrome on the Mac, so installed fonts work with no file.
// Example: {"family": "Helvetica Neue", "weight": 700, "condensed": true}.
export type TypeSpec = { family: string; weight?: number; condensed?: boolean };

export function typeStyle(t: TypeSpec | undefined, fallback: string, weight: number): React.CSSProperties {
  return {
    fontFamily: t?.family ? `"${t.family}", ${fallback}` : fallback,
    fontWeight: t?.weight ?? weight,
    fontStretch: t?.condensed ? "condensed" : "normal",
    letterSpacing: t?.condensed ? "-0.02em" : undefined,
  };
}
