# Shruti Portfolio

[View the live portfolio](https://kartikey2512.github.io/Shruti-Portfolio/) · [Alternate link](https://shruti-srivastava.kartikey-sri-6491.chatgpt.site)

A responsive engineering portfolio built with Three.js, vanilla JavaScript and locally served assets. Contact and résumé links open the hosted portfolio. Personal contact files are kept out of this repository. Its project illustrations show concepts from the work.

## Run locally

Serve the repository root over HTTP. For example, run `python3 -m http.server 8080` and visit http://localhost:8080/.

The HTML, CSS and main.js in the repository root are directly editable. Only the 3D viewer is bundled. Run `npm install --no-save three@0.178.0 esbuild@0.28.2` followed by `npx esbuild viewer-source.js --bundle --format=esm --minify --outfile=studio.js` to rebuild it.

## Interactive desk

Drag horizontally to rotate and vertically to change elevation. Tap to spin, double click to reset, or focus the model and use the left and right keys, Enter and Home. The viewer respects reduced motion. The Three.js scene uses baked lighting. Browsers without WebGL2 use the CPU renderer in sw.js. A static image covers loading and older browsers.

## Assets

The model source is for Blender 4.3. Run `blender -b -P model.py -- desk` from the repository root to render the poster. Other modes are emg, air, chip and bake. Baking produces a matched texture (bake.png) and model (model.bin). Encode the texture as studio.webp and gzip the mesh into desk.bin. The matching outputs belong together in the repository root.
