# Video and Transcription Linker

This Python project links MP4 video files with their corresponding SRT transcription files.

## Project Structure

- `src/` - Source code
- `videos/` - Place your MP4 video files here
- `transcriptions/` - Place your SRT transcription files here
- `output/` - Combined outputs will be created here

## How to Use

1. Place your MP4 video files in the `videos/` directory
2. Place your SRT transcription files in the `transcriptions/` directory
3. Make sure the SRT files have the same name as their corresponding MP4 files (e.g., `video1.mp4` and `video1.srt`)
4. Run the script: `python src/video_transcription_linker.py`

For burning subtitles and styling options, see `USAGE_AND_STYLING.md`.

The script will match videos with their transcriptions and create combined folders in the `output/combined/` directory.

## Example

If you have:

- `videos/interview.mp4`
- `transcriptions/interview.srt`

The script will create:

- `output/combined/interview/interview.mp4`
- `output/combined/interview/interview.srt`
