# video-youtube-profesional-con-animacion

Animated, narrated YouTube videos generated entirely in code: no stock photos, no talking characters. Each video has an offline neural voiceover, a synthesized soundtrack with sound effects, word-synced animation, a thumbnail, subtitles and upload metadata.

| Folder | Video | Length |
|---|---|---|
| `agujero-negro/` | ¿Qué te pasaría si cayeras en un agujero negro? (Spanish) | 4:21 |
| `black-hole/` | What Would Happen If You Fell Into a Black Hole? (English) | 3:51 |
| `backrooms/` | The Backrooms: How One Photo Became the Internet's Scariest Place | 4:13 |
| `earth/` | What If Earth Stopped Spinning? (Step by Step) | 3:51 |
| `shorts/` | Vertical 9:16 Shorts cut from the black hole video | ~30–60 s each |

Each video folder holds `thumbnail.jpg` (or `miniatura.jpg`), an `.srt` subtitle file and `youtube_info.md` with titles, description, chapters and tags. Rendered `.mp4` files are not stored in the repo: they're too large and can be rebuilt.

## How a video is built

Each video folder is self-contained:

- `script.json`: the narration, one string per scene.
- `audio/vo*.wav`: the voiceover, one file per scene. It was made with [Piper](https://github.com/rhasspy/piper) using the `en_US-ryan-high` voice, `--length-scale 1.12 --sentence-silence 0.55`.
- `audio/words.json`: word timestamps from faster-whisper (`small`, int8). Animations are cued to these words.
- `timing.py`: scene start times and word lookup (`kw` gives global time, `lk` gives scene-local time).
- `engine.py`: shared drawing helpers (skia text, glows, arrows, chapters, starfield, black hole renderer, film grain).
- `scenes*.py`: one function per scene, `scene(canvas, t)`.
- Project-specific renderers:
  - `backrooms/rooms.py`: a procedural yellow-rooms raycaster.
  - `earth/globe.py`: a stylised globe drawn from a Natural Earth coastline mask stored in `land.npy`.
- `audio.py`: synthesized music, sound effects, voice ducking and the final mix (`audio/mix.wav`).
- `render.py`: renders frames to `segs/` in parallel.
- `thumb.py`: draws the thumbnail.
- `srt.py`: writes the subtitles.

### Rebuild a video

```bash
pip install -r requirements.txt
sudo apt-get install -y ffmpeg libegl1 libgl1   # skia needs libEGL

cd earth
python3 audio.py                      # -> audio/mix.wav
python3 render.py still 12 60 140     # optional preview frames -> stills/
OMP_NUM_THREADS=1 python3 render.py video 4   # 4 worker processes -> segs/
python3 thumb.py && python3 srt.py
../tools/build.sh "$PWD" earth_youtube.mp4      # concat + loudnorm (-14 LUFS) + 12 Mbps H.264
```

To regenerate the voice from `script.json`, run `earth/voice.py`. It needs the Piper `en_US-ryan-high.onnx` voice model in `<project>/voices/` (or set `PIPER_VOICE`). The other projects used the same Piper and Whisper steps.

### Shorts

```bash
cd shorts
python3 make_shorts.py ../black-hole en ../black-hole/black_hole_youtube.mp4
```

## Tools

- `tools/build.sh <projdir> <out.mp4>`: joins the rendered segments and muxes the normalised audio.
- `tools/sheet.py <stills_dir> <prefix> <t1> <t2> ...`: makes a contact sheet of preview stills.
