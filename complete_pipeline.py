#!/usr/bin/env python3

import os
import json
from datetime import datetime
from dotenv import load_dotenv

from script_generator import ScriptGenerator
from gemini_tts_generator import GeminiTTSGenerator
from video_downloader import VideoDownloader
from opencv_video_editor import OpenCVVideoEditor

load_dotenv()

class CompletePipeline:
    def __init__(self):
        self.pexels_api_key = os.getenv('PEXELS_API_KEY', 'qYMVd9D9iB4XjEl3SL5hLtyEEEoSxmUyvgn7q7hlCUz0r54TkS1UpW9R')
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        
        if not self.gemini_api_key:
            print("Warning: GEMINI_API_KEY not found in environment variables")
            print("Please set your Gemini API key in .env file or environment")
        
        self.script_gen = None
        self.voice_gen = GeminiTTSGenerator(self.gemini_api_key)
        self.video_downloader = VideoDownloader(self.pexels_api_key)
        self.video_editor = OpenCVVideoEditor()
        
        os.makedirs('pipeline_output', exist_ok=True)
    
    def generate_complete_video(self, topic, duration=60, style="motivational", 
                              videos_per_prompt=2, output_name=None, use_slideshow=False):
        """
        Complete pipeline to generate video from topic including video composition
        
        Args:
            topic (str): Video topic
            duration (int): Target duration in seconds
            style (str): Script style (motivational, educational, entertaining)
            videos_per_prompt (int): Number of videos per visual prompt
            output_name (str): Custom output filename
            use_slideshow (bool): Use slideshow style instead of video concatenation
        
        Returns:
            dict: Pipeline results with file paths and metadata
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if not output_name:
            safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '_')).rstrip()[:30]
            safe_topic = safe_topic.replace(' ', '_')
            output_name = f"{safe_topic}_{timestamp}"
        
        results = {
            'topic': topic,
            'duration': duration,
            'style': style,
            'timestamp': timestamp,
            'output_name': output_name,
            'success': False,
            'files': {},
            'errors': []
        }
        
        try:
            print(f"Starting complete pipeline for: {topic}")
            print(f"Target duration: {duration}s | Style: {style}")
            print("="*60)
            
            # Step 1: Generate Script
            print("Step 1: Generating script with Gemini AI...")
            if not self.gemini_api_key:
                raise ValueError("Gemini API key required for script generation")
            
            if not self.script_gen:
                self.script_gen = ScriptGenerator(self.gemini_api_key)
            
            script_data = self.script_gen.generate_script(topic, duration, style)
            
            if not script_data:
                raise Exception("Failed to generate script")
            
            print(f"Script generated: {script_data['word_count']} words")
            print(f"Visual prompts: {len(script_data['visual_prompts'])}")
            
            # Save script
            script_path = f"pipeline_output/{output_name}_script.txt"
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(f"Topic: {topic}\\n")
                f.write(f"Style: {style}\\n")
                f.write(f"Duration: {duration}s\\n\\n")
                f.write("SCRIPT:\\n")
                f.write(script_data['script'])
                f.write("\\n\\nVISUAL PROMPTS:\\n")
                for i, prompt in enumerate(script_data['visual_prompts'], 1):
                    f.write(f"{i}. {prompt}\\n")
            
            results['files']['script'] = script_path
            results['script_text'] = script_data['script']
            results['visual_prompts'] = script_data['visual_prompts']
            
            # Step 2: Generate Voice (using Gemini TTS)
            print("\nStep 2: Converting script to speech with Gemini...")
            
            voice_filename = f"pipeline_output/{output_name}_voiceover.wav"
            
            try:
                self.voice_gen.generate_audio(script_data['script'], voice_filename)
                print(f"Voice generated: {voice_filename}")
                results['files']['audio'] = voice_filename
                audio_path = voice_filename
            except Exception as e:
                raise Exception(f"Failed to generate voice: {e}")
            
            # Step 3: Download Stock Videos
            print("\\nStep 3: Downloading stock videos...")
            downloaded_videos = self.video_downloader.search_and_download_videos(
                script_data['visual_prompts'],
                videos_per_prompt=videos_per_prompt
            )
            
            all_videos = []
            for prompt, videos in downloaded_videos.items():
                all_videos.extend(videos)
            
            if not all_videos:
                print("Warning: No videos downloaded, using slideshow fallback")
                use_slideshow = True
            else:
                print(f"Downloaded {len(all_videos)} videos")
            
            results['files']['videos'] = downloaded_videos
            results['total_videos'] = len(all_videos)
            
            # Step 4: Create Final Video
            print("\\nStep 4: Composing final video...")
            final_video_filename = f"{output_name}_final.mp4"
            
            if use_slideshow and all_videos:
                print("Creating slideshow-style video...")
                final_video_path = self.video_editor.create_slideshow(
                    audio_path=audio_path,
                    video_files=all_videos,
                    output_filename=final_video_filename,
                    slide_duration=duration // len(all_videos) if all_videos else 5
                )
            else:
                print("Creating concatenated video...")
                final_video_path = self.video_editor.create_video(
                    audio_path=audio_path,
                    video_files=all_videos,
                    output_filename=final_video_filename
                )
            
            if final_video_path:
                print(f"Final video created: {final_video_path}")
                results['files']['final_video'] = final_video_path
            else:
                results['errors'].append("Failed to create final video")
                print("Video composition failed")
            
            # Save metadata
            metadata_path = f"pipeline_output/{output_name}_metadata.json"
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, default=str)
            
            results['files']['metadata'] = metadata_path
            
            # Determine success
            results['success'] = len(results['errors']) == 0 and results['files'].get('final_video')
            
            print("\\n" + "="*60)
            if results['success']:
                print("COMPLETE PIPELINE FINISHED SUCCESSFULLY!")
                print(f"Final video: {final_video_path}")
                print(f"Script: {script_path}")
                print(f"Audio: {audio_path}")
                print(f"Videos used: {len(all_videos)}")
            else:
                print("PIPELINE COMPLETED WITH ISSUES:")
                for error in results['errors']:
                    print(f"  - {error}")
                print("\\nPartial files created - check pipeline_output/ folder")
            print("="*60)
            
        except Exception as e:
            error_msg = f"Pipeline failed: {str(e)}"
            print(f"Pipeline failed: {error_msg}")
            results['errors'].append(error_msg)
        
        return results
    
    def create_sample_video(self, use_slideshow=False):
        """Create a sample video for testing"""
        return self.generate_complete_video(
            topic="Building confidence through small daily wins",
            duration=30,
            style="motivational",
            videos_per_prompt=1,
            output_name="complete_sample",
            use_slideshow=use_slideshow
        )

def main():
    print("Complete AI Video Pipeline with OpenCV")
    print("=" * 60)
    
    pipeline = CompletePipeline()
    
    # Check if this is a test run
    test_mode = input("Run sample test? (y/n): ").lower().strip() == 'y'
    
    if test_mode:
        print("\\nRunning sample test...")
        slideshow_mode = input("Use slideshow style? (y/n): ").lower().strip() == 'y'
        result = pipeline.create_sample_video(use_slideshow=slideshow_mode)
        return
    
    # Get user input
    topic = input("\\nEnter video topic: ").strip()
    if not topic:
        topic = "achieving goals through consistent action"
    
    try:
        duration = int(input("Enter duration (seconds, default 60): ") or 60)
    except ValueError:
        duration = 60
    
    style = input("Enter style (motivational/educational/entertaining): ").strip().lower()
    if style not in ['motivational', 'educational', 'entertaining']:
        style = 'motivational'
    
    try:
        videos_per_prompt = int(input("Videos per prompt (default 2): ") or 2)
    except ValueError:
        videos_per_prompt = 2
    
    slideshow_mode = input("Use slideshow style? (y/n): ").lower().strip() == 'y'
    
    # Generate video
    print("\\nStarting complete pipeline...")
    result = pipeline.generate_complete_video(
        topic=topic,
        duration=duration,
        style=style,
        videos_per_prompt=videos_per_prompt,
        use_slideshow=slideshow_mode
    )
    
    if result['success']:
        print(f"\\nVideo generated successfully!")
        print(f"Check the final_videos/ folder for your completed video!")
    else:
        print(f"\\nPipeline completed with issues:")
        for error in result['errors']:
            print(f"   {error}")

if __name__ == "__main__":
    main()