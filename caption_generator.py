import os
from pydub import AudioSegment, silence
import math

class CaptionGenerator:
    def __init__(self):
        pass

    def generate_word_level_captions(self, audio_path, script_text):
        """
        Generates timed captions by aligning script sentences to audio silence chunks.
        
        Args:
            audio_path (str): Path to the audio file.
            script_text (str): The full script text.
            
        Returns:
            list: List of dicts {'text': str, 'start': float, 'end': float}
        """
        if not os.path.exists(audio_path):
            print(f"Audio file not found: {audio_path}")
            return []

        # Load audio
        try:
            audio = AudioSegment.from_file(audio_path)
        except Exception as e:
            print(f"Error loading audio for captions: {e}")
            return []

        # 1. Detect non-silent chunks (sentences/phrases)
        # Adjust silence_thresh and min_silence_len based on your TTS characteristics
        # Gemini TTS is usually clear, so -40dBFS is a good start.
        # min_silence_len=300ms helps separate distinct phrases.
        nonsilent_ranges = silence.detect_nonsilent(
            audio, 
            min_silence_len=300, 
            silence_thresh=audio.dBFS - 16,
            seek_step=10
        )
        
        # Convert ranges to seconds
        audio_segments = [(start / 1000.0, end / 1000.0) for start, end in nonsilent_ranges]
        
        if not audio_segments:
            # Fallback if silence detection fails: treat whole audio as one segment
            audio_segments = [(0.0, len(audio) / 1000.0)]

        # 2. Split script into sentences/phrases
        # We need to try to match the number of audio segments to text segments.
        # This is the tricky part. A simple heuristic is to split by punctuation.
        text_segments = self._split_text_smart(script_text)
        
        # 3. Align text to audio
        # If counts mismatch, we distribute evenly or merge. 
        # For simplicity/robustness, we'll map them proportionally.
        captions = []
        
        total_audio_segments = len(audio_segments)
        total_text_segments = len(text_segments)
        
        if total_text_segments == 0:
            return []

        # Map text segments to audio segments
        # We will iterate through text segments and assign them to a time range
        # derived from the audio segments.
        
        for i, text_seg in enumerate(text_segments):
            # Find roughly which audio segment this corresponds to
            # This is a linear mapping, which isn't perfect but better than nothing.
            # Ideally, we'd use ASR (Whisper), but we are sticking to simple logic.
            
            # Calculate relative position
            relative_pos = i / total_text_segments
            audio_idx = int(relative_pos * total_audio_segments)
            audio_idx = min(audio_idx, total_audio_segments - 1)
            
            # Get the time range for this "block" of text
            # We might want to span multiple audio segments if we have way more text than audio chunks
            # Or vice versa.
            
            # Simpler approach: 
            # Just distribute the text evenly across the *entire* valid audio duration (start of first to end of last)
            # But respecting the silence gaps would be better.
            
            # Let's use the audio_segments as "anchors".
            seg_start, seg_end = audio_segments[audio_idx]
            
            # If multiple text segments map to the same audio segment, we split that audio segment's time
            # Count how many text segments map to this audio_idx
            siblings = [j for j in range(total_text_segments) 
                        if int((j / total_text_segments) * total_audio_segments) == audio_idx]
            
            sibling_index = siblings.index(i)
            sibling_count = len(siblings)
            
            segment_duration = seg_end - seg_start
            sub_duration = segment_duration / sibling_count
            
            start_time = seg_start + (sibling_index * sub_duration)
            end_time = start_time + sub_duration
            
            # Now split this text segment into small "word chunks" for dynamic display
            chunk_captions = self._create_word_chunks(text_seg, start_time, end_time)
            captions.extend(chunk_captions)
            
        return captions

    def _split_text_smart(self, text):
        """Splits text into phrases based on punctuation."""
        import re
        # Split by . ? ! , ; : - and newlines
        # Keep the delimiters to attach them back or just ignore.
        # We want meaningful phrases.
        chunks = re.split(r'([.,!?;:\-\n]+)', text)
        
        results = []
        current = ""
        
        for chunk in chunks:
            if re.match(r'[.,!?;:\-\n]+', chunk):
                current += chunk
                if current.strip():
                    results.append(current.strip())
                current = ""
            else:
                current += chunk
        
        if current.strip():
            results.append(current.strip())
            
        return results

    def _create_word_chunks(self, text, start_time, end_time):
        """
        Splits a phrase into small word chunks (1-3 words) and assigns time 
        based on character length.
        """
        words = text.split()
        if not words:
            return []
            
        # Group into chunks of 1-3 words
        chunks = []
        current_chunk = []
        
        for word in words:
            current_chunk.append(word)
            # Break if chunk is long enough or ends with punctuation
            if len(current_chunk) >= 2 or (len(word) > 7) or word[-1] in ',.!?;:':
                chunks.append(" ".join(current_chunk))
                current_chunk = []
        
        if current_chunk:
            chunks.append(" ".join(current_chunk))
            
        # Calculate total characters to distribute time
        total_chars = sum(len(c) for c in chunks)
        if total_chars == 0: total_chars = 1
        
        total_duration = end_time - start_time
        
        results = []
        current_time = start_time
        
        for chunk in chunks:
            # Time proportional to length
            chunk_duration = (len(chunk) / total_chars) * total_duration
            # Ensure minimum readability time (optional, but might desync)
            
            results.append({
                'text': chunk,
                'start': current_time,
                'end': current_time + chunk_duration
            })
            current_time += chunk_duration
            
        return results
