# Script to add subtitles to video

import os
from pathlib import Path
from moviepy import VideoFileClip, TextClip, CompositeVideoClip
import re
import unicodedata

def time_to_seconds(time_str):
    """Convert SRT time format (HH:MM:SS,mmm) to seconds"""
    time_parts = re.split('[:,]', time_str)
    hours, minutes, seconds, milliseconds = map(int, time_parts)
    return hours * 3600 + minutes * 60 + seconds + milliseconds / 1000

def parse_srt(file_path):
    """Parse SRT file and return list of subtitle dictionaries.
    - Supports both LF and CRLF newlines
    - Ignores the numeric index line
    - Removes leading numbered bullets like "1.", "2.", etc. from text lines
    - Preserves multi-line text by joining with newlines
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Normalize newlines and split blocks on blank lines
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    blocks = re.split(r"\n\s*\n+", content.strip())

    subtitles = []
    for block in blocks:
        lines = [ln for ln in block.strip().split('\n') if ln is not None]
        if len(lines) >= 2:
            # lines[0]: index (ignored), lines[1]: timing, lines[2:]: text lines
            time_line = lines[1]
            if ' --> ' not in time_line:
                # Some malformed blocks may omit index; try treating first line as timing
                time_line = lines[0]
                text_lines = lines[1:]
            else:
                text_lines = lines[2:]

            start_time, end_time = time_line.split(' --> ')
            start_seconds = time_to_seconds(start_time)
            end_seconds = time_to_seconds(end_time)

            # Clean each text line: remove leading numbered bullets like "1. "
            cleaned_lines = [re.sub(r"^\s*\d+\.\s*", "", tl) for tl in text_lines]
            text = "\n".join(cleaned_lines).strip()
            # Normalize to NFC to ensure composed accents render consistently
            text = unicodedata.normalize('NFC', text)

            subtitles.append({
                'start': start_seconds,
                'end': end_seconds,
                'text': text
            })

    return subtitles

def add_subtitles_to_video(video_path, srt_path, output_path):
    """Add subtitles from SRT file to video"""
    # Load the video
    video = VideoFileClip(video_path)
    
    # Parse the SRT file
    subtitles = parse_srt(srt_path)
    
    # Create a list to hold all text clips
    text_clips = []
    
    # Style configuration (can be overridden via env vars)
    bottom_margin_px = int(os.environ.get("SUB_BOTTOM_MARGIN_PX", 60))
    extra_bottom_padding_px = int(os.environ.get("SUB_BOTTOM_EXTRA_PX", 16))
    relative_font_factor = float(os.environ.get("SUB_FONT_FACTOR", 0.045))  # fraction of video height
    max_width_ratio = float(os.environ.get("SUB_MAX_WIDTH_RATIO", 0.8))     # wrap at width %
    text_align = os.environ.get("SUB_ALIGN", "center")
    interline = int(os.environ.get("SUB_INTERLINE", 6))
    margin_y = int(os.environ.get("SUB_MARGIN_Y", 12))  # internal vertical padding to avoid ascender clipping
    stroke_width = int(os.environ.get("SUB_STROKE_WIDTH", 2))
    stroke_color = os.environ.get("SUB_STROKE_COLOR", "black")
    # Optional Unicode font path (TTF/OTF)
    preferred_font_path = os.environ.get("SUB_FONT_PATH", "").strip()

    # Try sensible macOS/Linux system fonts if no font provided
    candidate_fonts = [
        preferred_font_path,
        "/Library/Fonts/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial Unicode MS.ttf",
        "/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]

    chosen_font = None
    for fp in candidate_fonts:
        if fp and os.path.exists(fp):
            chosen_font = fp
            break

    # Base font size
    base_font_size = max(22, int(video.h * relative_font_factor))

    # Shadow configuration
    enable_shadow = os.environ.get("SUB_SHADOW", "1") != "0"
    shadow_offset_x = int(os.environ.get("SUB_SHADOW_DX", 2))
    shadow_offset_y = int(os.environ.get("SUB_SHADOW_DY", 2))
    shadow_opacity = float(os.environ.get("SUB_SHADOW_OPACITY", 0.25))

    for sub in subtitles:
        # Auto-size to avoid clipping: try reducing font size until it fits
        font_size = base_font_size
        max_text_height = int(video.h * 0.35)  # cap to 35% of frame height
        while True:
            text_clip = TextClip(
                text=sub['text'],
                font_size=font_size,
                color='white',
                method='caption',
                size=(int(video.w * max_width_ratio), None),
                text_align=text_align,
                font=chosen_font if chosen_font else None,
                interline=interline,
                margin=(None, margin_y),
                stroke_color=stroke_color if stroke_width > 0 else None,
                stroke_width=stroke_width if stroke_width > 0 else 0,
            )
            if text_clip.h + bottom_margin_px <= video.h and text_clip.h <= max_text_height:
                break
            # Reduce font size if too tall; stop at a reasonable minimum
            next_size = int(font_size * 0.9)
            if next_size >= 16 and next_size < font_size:
                font_size = next_size
                continue
            else:
                break

        # Compute position with a little space from bottom; clamp to top if needed
        x = int((video.w - text_clip.w) / 2)
        y = int(video.h - bottom_margin_px - extra_bottom_padding_px - text_clip.h)
        if y < 0:
            y = 0

        # Optional subtle shadow behind the main text
        if enable_shadow:
            shadow_clip = TextClip(
                text=sub['text'],
                font_size=font_size,
                color='black',
                method='caption',
                size=(int(video.w * max_width_ratio), None),
                text_align=text_align,
                font=chosen_font if chosen_font else None,
                interline=interline,
                margin=(None, margin_y),
            )
            shadow_clip = (
                shadow_clip
                .with_position((x + shadow_offset_x, y + shadow_offset_y))
                .with_start(sub['start'])
                .with_end(sub['end'])
                .with_opacity(shadow_opacity)
            )
            text_clips.append(shadow_clip)

        text_clip = (
            text_clip
            .with_position((x, y))
            .with_start(sub['start'])
            .with_end(sub['end'])
        )

        text_clips.append(text_clip)
    
    # Composite the video with text clips
    final_video = CompositeVideoClip([video] + text_clips)
    
    # Write the result
    final_video.write_videofile(output_path, codec='libx264', audio_codec='aac', temp_audiofile='temp-audio.m4a', remove_temp=True)
    
    # Close clips to free memory
    video.close()
    final_video.close()
    
    for clip in text_clips:        clip.close()

if __name__ == "__main__":
    # Define paths
    video_dir = Path("../videos")
    transcription_dir = Path("../transcriptions")
    output_dir = Path("../output")
    
    # Create output directory if it doesn't exist
    output_dir.mkdir(exist_ok=True)
    
    # Find matching video and SRT files
    video_files = list(video_dir.glob("*.mp4"))
    
    for video_path in video_files:
        srt_path = transcription_dir / f"{video_path.stem}.srt"
        
        if srt_path.exists():
            output_path = output_dir / f"{video_path.stem}_with_subtitles.mp4"
            
            print(f"Adding subtitles to {video_path.name}...")
            add_subtitles_to_video(str(video_path), str(srt_path), str(output_path))
            print(f"Saved video with subtitles to {output_path}")
        else:
            print(f"No SRT file found for {video_path.name}")
