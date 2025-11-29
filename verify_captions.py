import os
from caption_generator import CaptionGenerator
from opencv_video_editor import OpenCVVideoEditor
import cv2
import numpy as np

def test_caption_generation():
    print("Testing Caption Generator...")
    gen = CaptionGenerator()
    
    # Create a dummy audio file if not exists (or use a real one if available)
    # For this test, we'll mock the audio loading or just check the logic if we had a file.
    # Since we can't easily synthesize audio here without an API call, we'll skip the full audio load
    # and test the text splitting logic directly if possible, but the class is coupled to pydub.
    
    # Let's try to use an existing audio file from previous runs if available
    audio_path = "pipeline_output/sample_test_voiceover.wav"
    if not os.path.exists(audio_path):
        print(f"Skipping audio test: {audio_path} not found.")
        return

    script = "This is a test script. It has multiple sentences! We want to see if it splits correctly."
    captions = gen.generate_word_level_captions(audio_path, script)
    
    print(f"Generated {len(captions)} caption chunks.")
    for i, cap in enumerate(captions[:5]):
        print(f"{i}: {cap['text']} ({cap['start']:.2f}s - {cap['end']:.2f}s)")
        
    if len(captions) > 0:
        print("✅ Caption generation successful")
    else:
        print("❌ Caption generation failed (no captions)")

def test_video_rendering():
    print("\nTesting Video Rendering with PIL...")
    editor = OpenCVVideoEditor()
    
    # Create a dummy frame
    frame = np.zeros((1080, 1920, 3), dtype=np.uint8)
    
    # Test drawing text
    text = "Dynamic Caption Test"
    position = (None, 800) # Centered, bottom
    
    try:
        new_frame = editor._draw_text_pil(frame, text, position, font_size=80)
        
        # Check if frame is modified (sum of pixels should be > 0)
        if np.sum(new_frame) > 0:
            print("✅ Text drawing successful (frame modified)")
            
            # Save for manual inspection
            cv2.imwrite("test_caption_render.jpg", new_frame)
            print("Saved test_caption_render.jpg")
        else:
            print("❌ Text drawing failed (frame empty)")
            
    except Exception as e:
        print(f"❌ Error drawing text: {e}")

if __name__ == "__main__":
    test_caption_generation()
    test_video_rendering()
