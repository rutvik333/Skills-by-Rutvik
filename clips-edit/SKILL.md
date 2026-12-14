---
name: clips-edit
description: Create cinematic Instagram Reels and YouTube Shorts from supplied clips, with square footage centered in a vertical canvas, original dialogue, music ducking, impact effects and smoothly animated glowing captions. Use for Clips Edit, fan edits, dialogue edits and caption restyling.
---

# Clips Edit

Deliver an actual MP4 when rendering tools are available. Use a 1080 × 1080 picture centered on a 1080 × 1920 black canvas at 60 fps unless directed otherwise. Keep text inside the picture. Maintain any established audio and pacing when revising captions.

## Prepare the cut

1. Identify source, editing references and music separately. Inspect with ffprobe, listen to dialogue and sample both sides of cuts. For reference motion, inspect consecutive frames around text entrances, peaks and exits. Never copy channel branding. For AV1 decoding issues try FFmpeg with -c:v libdav1d before -i.
2. Choose a hook in the first second, a clear exchange, an action beat, and a payoff that loops back to the hook. Aim for 25–35 seconds where appropriate. Cut and reorder the supplied footage in an editor or with FFmpeg trim, atrim, setpts, asetpts and concat before running the renderer. Keep dialogue at natural speed. Place ramps on action, using short speed changes into an impact and a slower reaction. Retime sound effects to the revised cut. Check motion interpolation on faces and debris. The renderer converts cadence to 60 fps and does not generate intermediate motion or choose cuts.
3. Use clean sources before burned captions. Inspect the active picture boundaries. Remove baked bars before reframing. Use square pixels and SDR Rec.709 input. Apply any scene-specific grading to the prepared master. For a two-person reveal, composite two moving half-width crops in the master and animate a diagonal mask between them.
4. Transcribe by listening or using available transcription tools. Verify names and time each stressed word from the finished cut. Use exact dialogue. Keep action passages free of unrelated captions. Use licensed or supplied audio and identify unresolved music rights. With reference audio, isolate the bed if possible and listen for residual voices. Use original sound alone when appropriate.

## Run the renderer

Use Python 3.10+, FFmpeg with libx264 and ffprobe on PATH. Run from the extracted skill directory, with input and output paths pointing to a working directory. Copy assets/example.json to a new plan and replace the sample cues.

```sh
python -m pip install -r scripts/requirements.txt
python scripts/render.py master.mp4 plan.json reel.mp4
```

Append an optional music file as the fourth argument for automatic ducking against source audio. Use a fresh output path. The script keeps the timeline of the prepared master. It accepts the following JSON fields.

- **captions** contains arrays of [text, startSeconds, endSeconds, centerY, font, tint]. Use short uppercase phrases. Font 0 reveals tracked Montserrat from left to right, 1 lifts a glowing Cormorant Garamond word, 2 uses Poppins italic and 3 punches in condensed Bebas Neue. Tint 1 is emerald and 2 is warm red. Assign consistently by speaker. Use 500 and 575 for paired lines or 540 for one line. Shift to 680–760 to protect eyes. Keep Y between 125 and 955. Allow 0.25–0.5 seconds between the first line and emphasis and at least 0.6 seconds for each reveal. Align exits. Check unsupported glyphs and supply a compatible font for other scripts.
- **shots** contains [startSeconds, endSeconds, x0, y0, x1, y1, endZoom]. Set centers as fractions of the active frame from 0 to 1. Use separate ranges per shot. Start near the subject, ease toward the next position and finish at 1.03–1.12 zoom. Unspecified frames use center crop. These ranges control framing only.
- **crop** optionally contains [width, height, left, top] in input pixels after rotation. For an existing centered 1080 square in a 1080 × 1920 master use [1080,1080,0,420]. Omit for uncropped footage.
- **impacts** lists times in seconds for brief zoom, directional blur and light pulses. Match meaningful transients. **gain** sets the optional music multiplier before ducking. Start near 0.18. Trim the music to align the drop before mixing. Short beds loop.

## Verify and deliver

Inspect the opening, transitions, captions and last frame. Listen for clipping, competing speech and abrupt loops. Check stream durations, frame count and 420-pixel padding above and below. Use ffmpeg -i reel.mp4 -vn -af ebur128=peak=true -f null - to measure loudness. Aim for clear dialogue and true peak below −1 dBTP. Adjust and rerender if needed. Deliver the high-quality MP4 with any limitations. Add a short post caption or upload metadata when requested.
