# Writing a template the renderer can fill

Templates are yours. Keep them in your own project, never inside this skill. Each template is one HTML file plus a shared stylesheet beside it.

1. **Canvas.** Put `<meta name="canvas" content="1080x1350">` (or `1080x1920`) in the head, or the class `slide tall` on a 1080x1920 slide.
2. **Placeholders.** Write `{{name}}` wherever words change: `{{headline}}`, `{{kicker}}`, `{{count}}`, `{{body}}`. Values are escaped, so plain text is safe. `{{name|default}}` fills in the default when no value is given; `{{name|}}` means empty.
3. **Raw inserts.** A logo and font rules go in as `{{logo}}` or `{{fontfaces}}` and are passed with `--raw logo=path/to/logo.svg`. Never retype or redraw a logo in a template.
4. **Images and fonts.** Use `{{photo}}` in a `src` or `url()` and pass `--file photo=path.jpg`. Fonts load from local files only with the renderer's `--allow-file-access-from-files` (built in). Load each font with `@font-face` from a local file, never a web font link: a missing web font falls back to a system font with no error.
5. **Editable parts.** Mark each editable element with `data-edit` so a person editing by hand knows what to change.
6. **Safe zones.** Put a commented guide in the CSS with the numbers from the skill's table, and keep every text block inside them.
7. **Size steps.** Long text gets a smaller size class, not a squeezed layout. If it still crowds the frame, shorten the words or pick another item.

Test a new template with `--dry-run` and open the HTML before rendering.

## A starter template

Save as `card.html`, then run `python3 scripts/render.py card.html --set kicker="Tip 1" --set headline="Warm the pan first" --out out/`.

```html
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="canvas" content="1080x1350">
<style>
  /* Safe area for a 1080x1350 post: 84 px each side, 84 px top, 96 px bottom */
  html, body { margin: 0; width: 1080px; height: 1350px; }
  body { background: #f4efe6; color: #1d1b18; font-family: Georgia, serif; }
  .safe { position: absolute; inset: 84px 84px 96px 84px; display: flex; flex-direction: column; justify-content: flex-end; }
  .kicker { font: 600 34px/1.2 Helvetica, Arial, sans-serif; margin: 0 0 24px; }
  .headline { font-size: 96px; line-height: 1.05; margin: 0; }
  .count { position: absolute; top: 0; right: 0; font: 32px Helvetica, Arial, sans-serif; }
</style>
</head>
<body>
  <div class="safe">
    <p class="count" data-edit>{{count|}}</p>
    <p class="kicker" data-edit>{{kicker}}</p>
    <h1 class="headline" data-edit>{{headline}}</h1>
  </div>
</body>
</html>
```

Swap the colours and fonts for your own before you post anything made with it.
