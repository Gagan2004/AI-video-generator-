import cv2
import os
import numpy as np
import subprocess
from math import ceil

class OpenCVVideoEditor:
    def __init__(self, output_folder="final_videos"):
        self.output_folder = output_folder
        os.makedirs(output_folder, exist_ok=True)
    
    def create_video(self, audio_path, video_files, output_filename="final_video.mp4", 
                    target_resolution=(1920,1080), fps=30):
        """
        Create final video combining multiple video clips
        Note: Audio will need to be added separately
        
        Args:
            audio_path (str): Path to audio file (for reference)
            video_files (list): List of video file dictionaries
            output_filename (str): Output video filename
            target_resolution (tuple): Target video resolution
            fps (int): Output framerate
        
        Returns:
            str: Path to final video file (without audio)
        """
        try:
            if not video_files:
                print("No video files provided")
                return None
            
            # Calculate target duration based on audio if available
            target_duration = self._get_audio_duration(audio_path) if audio_path else 60
            print(f"Target duration: {target_duration:.2f}s")
            
            output_path = os.path.join(self.output_folder, output_filename)
            temp_video_path = output_path.replace('.mp4', '_temp.mp4')
            
            # Setup video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(temp_video_path, fourcc, fps, target_resolution)
            
            total_frames_needed = int(target_duration * fps)
            frames_written = 0
            
            print(f"Creating video with {total_frames_needed} frames at {fps} FPS")
            
            # Process each video file
            for i, video_file in enumerate(video_files):
                if frames_written >= total_frames_needed:
                    break
                    
                video_path = video_file['filepath']
                if not os.path.exists(video_path):
                    print(f"Video file not found: {video_path}")
                    continue
                
                frames_from_this_clip = self._add_video_frames(
                    out, video_path, target_resolution, 
                    frames_written, total_frames_needed, fps
                )
                
                frames_written += frames_from_this_clip
                print(f"Added {frames_from_this_clip} frames from {os.path.basename(video_path)}")
            
            out.release()
            
            if frames_written == 0:
                print("No frames were written")
                return None
            
            # If we have audio, combine it with the video
            if audio_path and os.path.exists(audio_path):
                final_path = self._combine_audio_video(temp_video_path, audio_path, output_path)
                # Clean up temp file
                try:
                    os.remove(temp_video_path)
                except:
                    pass
                return final_path
            else:
                # Rename temp file to final
                os.rename(temp_video_path, output_path)
                print(f"Video created (no audio): {output_path}")
                return output_path
                
        except Exception as e:
            print(f"Error creating video: {e}")
            return None
    
    def _resize_and_pad(self, frame, target_resolution):
        """Resize a frame to fit within target resolution while preserving aspect ratio."""
        target_w, target_h = target_resolution
        h, w, _ = frame.shape
        
        aspect_ratio = w / h
        target_aspect_ratio = target_w / target_h
        
        if aspect_ratio > target_aspect_ratio:
            # Fit to width
            new_w = target_w
            new_h = int(new_w / aspect_ratio)
        else:
            # Fit to height
            new_h = target_h
            new_w = int(new_h * aspect_ratio)
            
        resized_frame = cv2.resize(frame, (new_w, new_h))
        
        # Create a black background and paste the resized frame onto it
        background = np.zeros((target_h, target_w, 3), dtype=np.uint8)
        x_offset = (target_w - new_w) // 2
        y_offset = (target_h - new_h) // 2
        
        background[y_offset:y_offset + new_h, x_offset:x_offset + new_w] = resized_frame
        
        return background

    def _add_video_frames(self, out, video_path, target_resolution, frames_written, total_frames_needed, fps=30):
        """Add frames from a video file to the output, up to a max duration."""
        cap = cv2.VideoCapture(video_path)
        frames_added = 0
        max_frames_per_clip = 3.5 * fps  # Max 3.5 seconds per clip

        try:
            while frames_written + frames_added < total_frames_needed and frames_added < max_frames_per_clip:
                ret, frame = cap.read()
                if not ret:
                    # If the video is shorter than 5s and we still need frames, loop it
                    if cap.get(cv2.CAP_PROP_FRAME_COUNT) < max_frames_per_clip:
                        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        ret, frame = cap.read()
                        if not ret:
                            break  # Break if looping fails
                    else:
                        break # Don't loop longer videos

                frame = self._resize_and_pad(frame, target_resolution)
                out.write(frame)
                frames_added += 1
        
        except Exception as e:
            print(f"Error processing {video_path}: {e}")
        finally:
            cap.release()
        
        return frames_added
    
    def _get_audio_duration(self, audio_path):
        """Get audio duration using a simple approach"""
        try:
            # Try to use ffprobe if available
            result = subprocess.run([
                'ffprobe', '-v', 'quiet', '-show_entries', 
                'format=duration', '-of', 'csv=p=0', audio_path
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                return float(result.stdout.strip())
        except:
            pass
        
        # Fallback: estimate based on file size (very rough)
        if os.path.exists(audio_path):
            file_size = os.path.getsize(audio_path)
            # Rough estimate: ~1MB per minute for MP3
            estimated_duration = (file_size / (1024 * 1024)) * 60
            return min(estimated_duration, 300)  # Cap at 5 minutes
        
        return 60  # Default to 60 seconds
    
    def _combine_audio_video(self, video_path, audio_path, output_path):
        """Combine video and audio using subprocess (if ffmpeg available)"""
        try:
            # Try using ffmpeg to combine
            result = subprocess.run([
                'ffmpeg', '-i', video_path, '-i', audio_path,
                '-c:v', 'copy', '-c:a', 'aac', '-shortest',
                output_path, '-y'
            ], capture_output=True, text=True)
            
            if result.returncode == 0 and os.path.exists(output_path):
                print(f"Video with audio created: {output_path}")
                return output_path
                
        except Exception as e:
            print(f"FFmpeg not available for audio combination: {e}")
        
        # Fallback: return video-only file
        os.rename(video_path, output_path)
        print(f"Video created (audio combination failed): {output_path}")
        print(f"Audio file available separately: {audio_path}")
        return output_path
    
    def create_slideshow(self, audio_path, video_files, output_filename="slideshow.mp4", 
                        slide_duration=3, target_resolution=(1080, 1920), fps=30):
        """
        Create a slideshow-style video where each video plays for a fixed duration
        """
        try:
            if not video_files:
                return None
            
            output_path = os.path.join(self.output_folder, output_filename)
            temp_video_path = output_path.replace('.mp4', '_slideshow_temp.mp4')
            
            # Setup video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(temp_video_path, fourcc, fps, target_resolution)
            
            frames_per_slide = slide_duration * fps
            
            print(f"Creating slideshow: {len(video_files)} clips, {slide_duration}s each")
            
            for i, video_file in enumerate(video_files):
                video_path = video_file['filepath']
                if not os.path.exists(video_path):
                    continue
                
                cap = cv2.VideoCapture(video_path)
                
                # Get a representative frame (from middle of video)
                frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                middle_frame = frame_count // 2
                cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
                
                ret, frame = cap.read()
                if ret:
                    # Resize frame
                    frame = self._resize_and_pad(frame, target_resolution)
                    
                    # Write this frame for the slide duration
                    for _ in range(frames_per_slide):
                        out.write(frame)
                    
                    print(f"Added slide {i+1}: {os.path.basename(video_path)}")
                
                cap.release()
            
            out.release()
            
            # Combine with audio if available
            if audio_path and os.path.exists(audio_path):
                final_path = self._combine_audio_video(temp_video_path, audio_path, output_path)
                try:
                    os.remove(temp_video_path)
                except:
                    pass
                return final_path
            else:
                os.rename(temp_video_path, output_path)
                return output_path
                
        except Exception as e:
            print(f"Error creating slideshow: {e}")
            return None

if __name__ == "__main__":
    editor = OpenCVVideoEditor()
    
    # Test with existing files
    sample_videos = []
    downloads_dir = "downloads"
    
    if os.path.exists(downloads_dir):
        video_files = [f for f in os.listdir(downloads_dir) if f.endswith('.mp4')]
        for video_file in video_files[:3]:  # Use first 3 videos
            sample_videos.append({
                'filepath': os.path.join(downloads_dir, video_file),
                'filename': video_file
            })
    
    sample_audio = "pipeline_output/sample_test_voiceover.mp3"
    
    if sample_videos:
        print(f"Testing OpenCV video editor with {len(sample_videos)} videos")
        
        # Test regular video composition
        result = editor.create_video(
            audio_path=sample_audio if os.path.exists(sample_audio) else None,
            video_files=sample_videos,
            output_filename="test_opencv_video.mp4"
        )
        
        if result:
            print(f"Success! Video created: {result}")
        else:
            print("Regular video creation failed, trying slideshow...")
            
            # Try slideshow approach
            result = editor.create_slideshow(
                audio_path=sample_audio if os.path.exists(sample_audio) else None,
                video_files=sample_videos,
                output_filename="test_slideshow.mp4",
                slide_duration=5
            )
            
            if result:
                print(f"Slideshow created: {result}")
            else:
                print("Both methods failed")
    else:
        print(f"No videos found in {downloads_dir} for testing")