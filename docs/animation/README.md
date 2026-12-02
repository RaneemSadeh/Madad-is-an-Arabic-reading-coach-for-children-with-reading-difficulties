# Madad prototype animation (three.js)

`scene.html` builds the 3D scene. The video follows the storyboard: big view, zoom to the book, then the ring's live camera view. `pages.js` draws the Arabic children's story, «سَلْمَى وَالْقِطَّةُ», onto the book's page textures. `render.js` renders the frames headlessly.

The scene uses three third-party models. They are **not committed**; place them in `models/` with the same folder names:
- `fc01a035-stylized_character_base/` (the character, posed in code: two-bone IK for the arms, head tilt)
- `f93dae66-moebius-ring/x/` (the Möbius ring, extracted from `source/Moebius.7z`, with a camera lens added in code)
- `a72c510b-1973_vintage_dinosaurs_exploring_earth_book/` (the book mesh; its original pages are replaced by our Arabic pages, and its middle page is turned the Arabic way, left to right)

```bash
npm install three@0.160.0
python3 -m http.server 8765          # from this folder
node render.js 30                     # frames/ at 30 fps
ffmpeg -framerate 30 -i frames/f%04d.png -c:v libx264 -pix_fmt yuv420p madad_ring_demo.mp4
```
Open `scene.html?mode=hero` for the README banner still. Fonts: Baloo Bhaijaan 2 and Readex Pro (SIL OFL).
