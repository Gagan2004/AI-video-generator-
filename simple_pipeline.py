#!/usr/bin/env python3

import os
import json
from datetime import datetime
from dotenv import load_dotenv

from script_generator import ScriptGenerator
from voice_generator import VoiceGenerator
from video_downloader import VideoDownloader

load_dotenv()

class SimplePipeline:
    def __init__(self):
        self.pexels_api_key = os.getenv('PEXELS_API_KEY', 'qYMVd9D9iB4XjEl3SL5hLtyEEEoSxmUyvgn7q7hlCUz0r54TkS1UpW9R')
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        
        if not self.gemini_api_key:
            print("⚠️  Warning: GEMINI_API_KEY not found in environment variables")
            print("   Please set your Gemini API key in .env file or environment")
        
        self.script_gen = None
        self.voice_gen = VoiceGenerator()
        self.video_downloader = VideoDownloader(self.pexels_api_key)
        
        os.makedirs('pipeline_output', exist_ok=True)
    
    def generate_content(self, topic, duration=60, style="motivational", 
                        videos_per_prompt=2, output_name=None):
        """
        Generate script, voice, and download videos (without final composition)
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
            print(f"Starting simple pipeline for: {topic}")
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
            
            # Step 2: Generate Voice (basic version)
            print("\\nStep 2: Converting script to speech...")
            
            # Use basic gTTS without pydub enhancement
            from gtts import gTTS
            voice_filename = f"pipeline_output/{output_name}_voiceover.mp3"
            
            try:
                tts = gTTS(text=script_data['script'], lang='en', slow=False)
                tts.save(voice_filename)
                print(f"Voice generated: {voice_filename}")
                results['files']['audio'] = voice_filename
            except Exception as e:
                print(f"Voice generation failed: {e}")
                results['errors'].append(f"Voice generation failed: {e}")
            
            # Step 3: Download Stock Videos
            print("\\nStep 3: Downloading stock videos...")
            downloaded_videos = self.video_downloader.search_and_download_videos(
                script_data['visual_prompts'][:5],  # Limit to first 5 prompts
                videos_per_prompt=videos_per_prompt
            )
            
            all_videos = []
            for prompt, videos in downloaded_videos.items():
                all_videos.extend(videos)
            
            if not all_videos:
                print("Warning: No videos downloaded")
            else:
                print(f"Downloaded {len(all_videos)} videos")
            
            results['files']['videos'] = downloaded_videos
            results['total_videos'] = len(all_videos)
            
            # Save metadata
            metadata_path = f"pipeline_output/{output_name}_metadata.json"
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, default=str)
            
            results['files']['metadata'] = metadata_path
            results['success'] = True
            
            print("\\n" + "="*60)
            print("SIMPLE PIPELINE COMPLETED!")
            print(f"Script: {script_path}")
            if results['files'].get('audio'):
                print(f"Audio: {results['files']['audio']}")
            print(f"Videos: {len(all_videos)} downloaded")
            print(f"Metadata: {metadata_path}")
            print("\\nNote: Video composition requires MoviePy (not available)")
            print("You can manually combine the audio and videos using video editing software")
            print("="*60)
            
        except Exception as e:
            error_msg = f"Pipeline failed: {str(e)}"
            print(f"Pipeline failed: {error_msg}")
            results['errors'].append(error_msg)
        
        return results
    
    def create_sample(self):
        """Create a sample for testing"""
        return self.generate_content(
            topic="The importance of daily exercise",
            duration=30,
            style="motivational",
            videos_per_prompt=1,
            output_name="sample_test"
        )

def main():
    print("Simple AI Video Pipeline (No Video Composition)")
    print("=" * 60)
    
    pipeline = SimplePipeline()
    
    # Get user input
    topic = input("\\nEnter video topic: ").strip()
    if not topic:
        topic = "building healthy habits for success"
    
    try:
        duration = int(input("Enter duration (seconds, default 60): ") or 60)
    except ValueError:
        duration = 60
    
    style = input("Enter style (motivational/educational/entertaining): ").strip().lower()
    if style not in ['motivational', 'educational', 'entertaining']:
        style = 'motivational'
    
    # Generate content
    print("\\nStarting pipeline...")
    result = pipeline.generate_content(
        topic=topic,
        duration=duration,
        style=style,
        videos_per_prompt=2
    )
    
    if result['success']:
        print(f"\\nContent generated successfully!")
        print(f"Output files in: pipeline_output/")
    else:
        print(f"\\nPipeline failed:")
        for error in result['errors']:
            print(f"   {error}")

if __name__ == "__main__":
    main()