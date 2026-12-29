# Dat Nguyen: films and lessons made with AI

A small site for two channels, with guides on working with Claude:

- **Drawn by Nobody**: films made at home with AI, including the parts that broke. In English.
- **AI Knowledge**: how to use AI, step by step. In Vietnamese.

FLUX.2 klein 4B drew the four main pictures and the town on a Mac. The prompts of the four are in `draw/request.py`. The other pictures come from the videos.

## Pages

Edit the homepage, `index.html`, by hand. Keep it calm: one idea and one 3D object for each part, one main button, no prompts, charts or questions. Those stand on the video, channel and About pages. The menu is Home, About, Projects and Guides. It stands in `MENU` in `src/pages.py`; the homepage has its own copy. `src/pages.py` writes every page except the homepage. About and Projects are in `src/site_pages.py`. The text of the guides is in `src/guides.py`, and their templates are in `guides/files/`. After a change, run:

```bash
python3 src/pages.py
```

It's a static page. Serve the folder with any web server, for example `python3 -m http.server`.

Fonts: Roboto and JetBrains Mono, SIL Open Font License 1.1.

## Logo

The files are in `brand/`. The header uses `logo.svg`, the browser tab `icon-small.svg`, phones `apple-touch-icon.png`.

## 3D

`src/scene.js` holds the three.js scenes. On the homepage a pencil draws the town once (`hero`). The page loads the bundle, `js/scene.min.js`. After changing the source, rebuild it:

```bash
npx --package=esbuild --package=three@0.188.0 -c 'NODE_PATH="$(dirname "$(dirname "$(which esbuild)")")" esbuild src/scene.js --bundle --minify --format=esm --target=es2021 --legal-comments=eof --outfile=js/scene.min.js'
```

three.js: MIT License. Without WebGL the page shows a flat version.

After changing CSS or JavaScript, raise the `?v=` number in `index.html` so browsers fetch the new files, then run `python3 src/pages.py` to copy the number to the other pages.
