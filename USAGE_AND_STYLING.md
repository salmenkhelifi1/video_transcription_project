# Video Subtitles - Usage and Styling Guide

## What this project does

- Pairs `videos/<name>.mp4` with `transcriptions/<name>.srt`
- Cleans SRT (ignores index numbers; removes leading bullets like `1.`)
- Burns subtitles into the video using MoviePy
- Writes output to `output/<name>_with_subtitles.mp4`

## Run the project

```bash
cd /Users/salmenkhelifi/Documents/video_transcription_project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cd src
python add_subtitles_to_video.py
```

## Change subtitle style (no code edits)

You can control styling via environment variables before running the script.

- SUB_FONT_FACTOR: base size as a fraction of video height (default 0.045)
- SUB_BOTTOM_MARGIN_PX: pixels above bottom (default 60)
- SUB_MAX_WIDTH_RATIO: wrap width as fraction of video width (default 0.80)
- SUB_ALIGN: caption alignment within wrapped area: `left` | `center` | `right` (default `center`)
- SUB_FONT_PATH: full path to a TTF/OTF font to ensure proper Unicode (é, à, ç)

### Example presets

- Professional landing look (clean, slightly larger):

```bash
export SUB_FONT_FACTOR=0.050
export SUB_BOTTOM_MARGIN_PX=80
export SUB_MAX_WIDTH_RATIO=0.85
export SUB_ALIGN=center
```

- Compact captions (smaller, tighter at bottom):

```bash
export SUB_FONT_FACTOR=0.040
export SUB_BOTTOM_MARGIN_PX=50
export SUB_MAX_WIDTH_RATIO=0.80
export SUB_ALIGN=center
```

- Left-aligned paragraph style:

```bash
export SUB_FONT_FACTOR=0.048
export SUB_BOTTOM_MARGIN_PX=72
export SUB_MAX_WIDTH_RATIO=0.90
export SUB_ALIGN=left
```

- Force a Unicode-capable font to fix accents:

```bash
# macOS example
export SUB_FONT_PATH="/Library/Fonts/Arial Unicode.ttf"
# Linux example
# export SUB_FONT_PATH="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
```

Then run:

```bash
cd /Users/salmenkhelifi/Documents/video_transcription_project/src
python add_subtitles_to_video.py
```

## How to change style in code (optional)

Open `src/add_subtitles_to_video.py` and adjust these defaults:

- `relative_font_factor` (used for `SUB_FONT_FACTOR`)
- `bottom_margin_px` (used for `SUB_BOTTOM_MARGIN_PX`)
- `max_width_ratio` (used for `SUB_MAX_WIDTH_RATIO`)
- `text_align` (used for `SUB_ALIGN`)
- `candidate_fonts` (add your font path for `SUB_FONT_PATH` discovery)

The script auto-scales text to avoid cropping and clamps the vertical position if needed.

## SRT expectations and cleaning

- Put `.srt` files in `transcriptions/` with the same base name as the video.
- The parser supports Windows and Unix newlines, ignores numeric index lines, and removes leading numbered bullets like `1.`, `2.`, `3.` from text.

## Common issues and fixes

- Accented characters not displaying correctly: set `SUB_FONT_PATH` to a Unicode font file.
- Text cuts off: reduce `SUB_FONT_FACTOR` or increase `SUB_MAX_WIDTH_RATIO`; the script also auto-sizes to fit.
- Subtitles too low/high: change `SUB_BOTTOM_MARGIN_PX`.
