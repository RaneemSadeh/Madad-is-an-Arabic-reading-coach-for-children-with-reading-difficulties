# Submission video sources

The ADC26 video (about 1:50, 1920×1080) is cut from six parts:

| # | Part | Source |
|---|---|---|
| 01 | Reading with the ring: raw finger-camera footage | recorded prototype video (not committed) |
| 02 | The code: animated walk-through of `pointer.py`, `gop.py` and the adaptive scheduler | `motion.html?m=code` |
| 03 | The AI, live: the same footage with the live overlay and the session report | recorded prototype video (not committed) |
| 04 | Building the ring: parts, assembly, USB connection, pointing at the page | `proto.html` (three.js) |
| 05 | A child with the ring | `../scene.html` → `docs/media/madad_ring_demo.mp4` |
| — | Title, chapter cards and end card | `motion.html?m=title`, `?m=chap&...&alpha=1`, `?m=end` |

Render frames with `node prender.js "<page>" <out_dir> 30 1920 1080`. Pages are served from the folder that also holds `../scene.html`, `fonts_local.css`, `node_modules/three` and `models/` (the same setup as the 3D scene). Pages whose URL contains `alpha` are captured with a transparent background so ffmpeg can overlay them. The music bed is synthesised (numpy sine chords), so there are no third-party audio rights.
