# Video and Transcription Linker
# This script connects MP4 video files with their corresponding SRT transcription files

import os
import glob
import shutil
from pathlib import Path

class VideoTranscriptionManager:
    def __init__(self, video_dir="../videos", transcription_dir="../transcriptions", output_dir="../output"):
        self.video_dir = Path(video_dir)
        self.transcription_dir = Path(transcription_dir)
        self.output_dir = Path(output_dir)
        
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(exist_ok=True)
    
    def find_matching_files(self):
        """Find matching MP4 and SRT files based on filename"""
        video_files = list(self.video_dir.glob("*.mp4"))
        srt_files = list(self.transcription_dir.glob("*.srt"))
        
        matches = []
        for video in video_files:
            # Look for corresponding SRT file with the same name
            srt_file = self.transcription_dir / f"{video.stem}.srt"
            if srt_file.exists():
                matches.append((video, srt_file))
            else:
                print(f"Warning: No SRT file found for {video}")
        
        return matches
    
    def create_combined_output(self):
        """Create a combined directory with matched video and transcription files"""
        matches = self.find_matching_files()
        combined_dir = self.output_dir / "combined"
        combined_dir.mkdir(exist_ok=True)
        
        for video_path, srt_path in matches:
            # Create a subdirectory for each video and its transcription
            video_output_dir = combined_dir / video_path.stem
            video_output_dir.mkdir(exist_ok=True)
            
            # Copy video file
            shutil.copy2(video_path, video_output_dir / video_path.name)
            
            # Copy SRT file
            shutil.copy2(srt_path, video_output_dir / srt_path.name)
            
            print(f"Created combined output for {video_path.stem}")
        
        print(f"Combined output created in {combined_dir}")
    
    def list_all_files(self):
        """List all video and transcription files"""
        print("Video files:")
        for video in self.video_dir.glob("*.mp4"):
            print(f"  - {video.name}")
        
        print("\nTranscription files:")
        for srt in self.transcription_dir.glob("*.srt"):
            print(f"  - {srt.name}")

if __name__ == "__main__":
    # Initialize the manager
    manager = VideoTranscriptionManager()
    
    print("Video and Transcription Manager")
    print("===============================")
    
    # List all available files
    manager.list_all_files()
    
    print("\nCreating combined output...")
    manager.create_combined_output()