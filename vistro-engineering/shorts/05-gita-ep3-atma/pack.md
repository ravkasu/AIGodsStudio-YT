# Vistro Short 05: Bhagavad Gita Episode 3, the eternal soul (Telugu)

Follows Gita ep2 (Arjuna's grief), which ends with "అప్పుడు కృష్ణుడు మాట్లాడటం మొదలుపెట్టాడు".
Format copied from the ep2 reference (ffprobe + stills only): 2160x3840 vertical, 30 fps, ~37 s,
6 painted scenes of ~6 s with slow camera moves, Telugu-only captions in white with a dark outline,
broken into short phrase lines at mid-frame, natural pauses between lines.

Render: `python3 studio/storycut.py shorts/05-gita-ep3-atma/story.json out.mp4 --size 4k`
Needs: img/shot1-6.jpg (see image_prompts.md) and voice_te.wav (natural spoken Telugu).
Shot "end" times are placeholders; set them from the voice line timings before the final render.
