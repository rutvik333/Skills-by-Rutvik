# Portable production guide

Extract the entire folder. Give a coding AI the folder and the prompt below. If ZIP upload is unsupported, extract locally and open the folder in an AI coding workspace.

> Read SKILL.md and references/production.md. Use Crux Motion to create a 30-second English Short explaining how the Panama Canal lifts ships. Verify the facts, animate the water and lock gates using original geometry, add a globe locator and minimal captions. Use my attached audio unchanged if present. Render and inspect the finished 1080 × 1920 MP4. Include sources.

## Setup

Tested on Linux with Python 3.12, Mesa EGL software rendering, FFmpeg and ffprobe. Other operating systems may require OpenGL context adjustments. Install system packages such as ffmpeg, libegl1, libgl1-mesa-dri and libgl1 on Debian or Ubuntu if absent. Allow several GB of RAM. From the extracted root run

    python3 -m venv .venv
    . .venv/bin/activate
    python -m pip install -r scripts/requirements.txt
    python scripts/render.py references/demo.json shots.jpg --sheet
    python scripts/render.py references/road.json example.mp4

The example is silent by design. The atlas is a color-graded composite of Natural Earth II and Natural Earth shaded relief, public domain, https://www.naturalearthdata.com/. Fonts are Liberation, licensed under SIL OFL 1.1 in assets/FONT-LICENSE.txt. No paid assets, source videos or credentials are needed. No TTS model is included.

## Create a new episode

Copy references/road.json or references/dust.json to story.json. Replace all timings and text. Measure the narration first. Use AAC in M4A or MP4 for direct audio stream copy. WAV and MP3 are encoded to AAC. Use zero-start audio with a known duration. If the codec has no reported duration, convert to WAV first.

    ffprobe -v error -select_streams a:0 -show_entries stream=duration -of csv=p=0 voice.m4a
    python scripts/render.py story.json review.jpg --sheet
    python scripts/render.py story.json final.mp4 --audio voice.m4a
    ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames final.mp4
    ffmpeg -v error -i final.mp4 -f null -

For AAC compare the audio hashes of the input and output using the following command on each file.

    ffmpeg -v error -i final.mp4 -map 0:a:0 -c copy -f hash -

Use absolute end times in seconds for each shot's "until". End the final shot at the audio duration. The renderer rejects differences above 0.15 seconds. Captions are sorted pairs [start_seconds, phrase]. Use an empty phrase to clear the text. The renderer takes one UTF-8 JSON file and streams frames to FFmpeg at 30 fps, H.264 CRF 15, 1080 × 1920. Original audio is never trimmed. FFmpeg overwrites the chosen output, so use a new name.

## Visual vocabulary

Each shot has a "kind", "until" and optional short "label". See demo.json for all ten types.

- drive and stop use an animated SUV, depth-tested road and forest in scripts/drive.py. Adjust camera paths, speed, paint, lighting and geometry to fit the real situation. The barrier is illustrative.
- dunes, wind and forest use a moving perspective camera over procedural terrain in scripts/landscape.py. Forest accepts "rain": true. These scenes are illustrations, not satellite observations.
- globe uses "start" and "end" as [longitude, latitude, globe_radius_pixels]. Larger radius zooms in. Use "pins" as [[longitude, latitude, label]] and "path" as sampled [longitude, latitude] pairs. Coordinates are geographic degrees, east and north positive. Use verified waypoints, especially for roads. For close-ups use appropriate verified vector or elevation data and include attribution. This atlas is for global and regional shots. The engine does not hide pins on the far side. Break long paths into visible segments.
- dust, green and storm are specific to the Sahara–Amazon transport, hypothetical greening and Atlantic circulation examples. Adapt the bounds and formulas in scripts/world.py before using elsewhere. The storm is illustrative.
- bars accepts one to five [label, nonnegative value] pairs with at least one positive value. Give units in the shot label. Replace the demonstration values with sourced numbers.

## Extend to any topic

Add a branch before the unknown-kind error in scripts/render.py inside shot(s,u,t). The scene returns a 1080 × 1920 RGB Pillow image named im. u runs from zero to one for that shot and t is the absolute time in seconds. Use a deterministic seed. For a new 2D process, create a separate module with a function like this one. Adapt physics and timings to the subject.

    def lock(u):
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (1080,1920), "#132e43")
        d = ImageDraw.Draw(im)
        f = min(1,max(0,(u-.12)/.76))
        y = round(1130-480*f*f*(3-2*f))
        d.rectangle((0,650,180,1500), fill="#138ca5")
        d.rectangle((900,1130,1080,1500), fill="#138ca5")
        d.rectangle((180,y,900,1500), fill="#21b4ca")
        for x in (180,900):
            d.rectangle((x-16,525,x+16,1500), fill="#b9c7ce")
        d.polygon([(330,y-60),(750,y-60),(695,y+12),(389,y+12)], fill="#ffb431")
        d.rectangle((425,y-125,585,y-60), fill="white")
        return im

This illustrates the filling phase only. Show entry and exit separately. For new 3D subjects reuse the camera, geometry helpers and shaders in drive.py. For Hindi install a licensed Devanagari font such as Noto Sans Devanagari Bold, point font() in world.py at it and verify Pillow supports libraqm. The bundled fonts cover Latin scripts. If EGL fails, try LIBGL_ALWAYS_SOFTWARE=1 and ensure Mesa drivers are available. Without OpenGL, globe and bars still run. Never present a silent draft or placeholder as a completed voiced video.
