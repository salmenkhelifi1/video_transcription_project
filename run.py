# Simple runner for the Video and Transcription Linker

import sys
from src.video_transcription_linker import VideoTranscriptionManager

if __name__ == "__main__":
    print("Running Video and Transcription Linker...")
    manager = VideoTranscriptionManager()
    
    # List all available files
    manager.list_all_files()
    
    print("\nCreating combined output...")
    manager.create_combined_output()
    
    print("\nDone!")
    print(f"Check the {manager.output_dir}/combined directory for results.")