import os
import re
import requests
from datetime import datetime

class VideoDownloader:
    def __init__(self, api_key, download_folder='downloads'):
        self.api_key = api_key
        self.headers = {'Authorization': api_key}
        self.download_folder = download_folder
        os.makedirs(download_folder, exist_ok=True)
    
    def search_and_download_videos(self, prompts, videos_per_prompt=2, min_duration=5):
        """
        Download videos based on visual prompts
        
        Args:
            prompts (list): List of search prompts for videos
            videos_per_prompt (int): Number of videos to download per prompt
            min_duration (int): Minimum video duration in seconds
        
        Returns:
            dict: Dictionary mapping prompts to downloaded video files
        """
        downloaded_videos = {}
        
        for i, prompt in enumerate(prompts):
            print(f"Searching videos for: {prompt}")
            
            try:
                videos = self._search_videos(prompt, videos_per_prompt * 2, min_duration)
                
                if not videos:
                    print(f"No videos found for prompt: {prompt}")
                    continue
                
                prompt_videos = []
                downloaded_count = 0
                
                for video in videos:
                    if downloaded_count >= videos_per_prompt:
                        break
                    
                    video_file = self._download_video(video, i, prompt)
                    if video_file:
                        prompt_videos.append(video_file)
                        downloaded_count += 1
                
                downloaded_videos[prompt] = prompt_videos
                print(f"Downloaded {len(prompt_videos)} videos for: {prompt}")
                
            except Exception as e:
                print(f"Error processing prompt '{prompt}': {e}")
                downloaded_videos[prompt] = []
        
        return downloaded_videos
    
    def _search_videos(self, query, per_page=10, min_duration=5):
        """Search for videos using Pexels API"""
        url = f"https://api.pexels.com/videos/search"
        params = {
            'query': query,
            'per_page': min(per_page, 80),
            'orientation': 'landscape'
        }
        
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        
        data = response.json()
        videos = data.get('videos', [])
        
        filtered_videos = []
        for video in videos:
            if video.get('duration', 0) >= min_duration:
                filtered_videos.append(video)
        
        return filtered_videos
    
    def _download_video(self, video_data, prompt_index, prompt):
        """Download a single video"""
        try:
            video_files = video_data.get('video_files', [])
            if not video_files:
                return None
            
            best_video = self._select_best_quality(video_files)
            if not best_video:
                return None
            
            video_url = best_video['link']
            
            safe_prompt = re.sub(r'[^\w\s-]', '', prompt).strip()
            safe_prompt = re.sub(r'[\s_]+', '_', safe_prompt)[:50]
            
            timestamp = datetime.now().strftime("%H%M%S")
            filename = f"{prompt_index:02d}_{safe_prompt}_{timestamp}.mp4"
            filepath = os.path.join(self.download_folder, filename)
            
            print(f"Downloading: {filename}")
            
            response = requests.get(video_url, stream=True)
            response.raise_for_status()
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            file_size_mb = os.path.getsize(filepath) / (1024 * 1024)
            print(f"Downloaded: {filename} ({file_size_mb:.1f} MB)")
            
            return {
                'filepath': filepath,
                'filename': filename,
                'duration': video_data.get('duration', 0),
                'width': best_video.get('width', 0),
                'height': best_video.get('height', 0),
                'prompt': prompt
            }
            
        except Exception as e:
            print(f"Error downloading video: {e}")
            return None
    
    def _select_best_quality(self, video_files):
        """Select the best quality video file"""
        hd_videos = [v for v in video_files if v.get('quality') == 'hd']
        if hd_videos:
            return hd_videos[0]
        
        sd_videos = [v for v in video_files if v.get('quality') == 'sd']
        if sd_videos:
            return sd_videos[0]
        
        return video_files[0] if video_files else None
    
    def get_video_info(self, filepath):
        """Get video information"""
        try:
            from moviepy.editor import VideoFileClip
            
            with VideoFileClip(filepath) as clip:
                return {
                    'duration': clip.duration,
                    'fps': clip.fps,
                    'size': clip.size,
                    'filename': os.path.basename(filepath)
                }
        except Exception as e:
            print(f"Error getting video info: {e}")
            return None

if __name__ == "__main__":
    PEXELS_API_KEY = 'qYMVd9D9iB4XjEl3SL5hLtyEEEoSxmUyvgn7q7hlCUz0r54TkS1UpW9R'
    
    downloader = VideoDownloader(PEXELS_API_KEY)
    
    sample_prompts = [
        "mountain sunrise landscape",
        "business team collaboration",
        "runner finishing race triumph"
    ]
    
    print("Starting video downloads...")
    results = downloader.search_and_download_videos(sample_prompts, videos_per_prompt=1)
    
    print("\nDownload Summary:")
    for prompt, videos in results.items():
        print(f"{prompt}: {len(videos)} videos downloaded")
        for video in videos:
            print(f"  - {video['filename']} ({video['duration']}s)")