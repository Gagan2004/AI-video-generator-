import os
import wave
import time
import random
import google.generativeai as genai

class GeminiTTSGenerator:
    def __init__(self, api_key):
        if not api_key:
            raise ValueError("Gemini API key is required for GeminiTTSGenerator.")
        # In case the API key is not configured, this will raise an exception.
        # It's better to let it fail early.
        genai.configure(api_key=api_key)
        self.client = genai.GenerativeModel("models/gemini-2.5-flash-preview-tts")

    def _save_wave_file(self, filename, pcm_data, channels=1, sample_width=2, rate=24000):
        """Saves PCM audio data to a .wav file."""
        try:
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            with wave.open(filename, "wb") as wf:
                wf.setnchannels(channels)
                wf.setsampwidth(sample_width)
                wf.setframerate(rate)
                wf.writeframes(pcm_data)
            print(f"✅ Successfully saved audio to: {filename}")
        except Exception as e:
            print(f"❌ Error saving wave file: {e}")
            raise

    def generate_audio(self, text_to_speak, output_path, voice_name="Zubenelgenubi",
                        audio_description="""A deep, captivating male voice that immediately grabs attention — commanding but controlled, intense yet relatable. Each word should sound like it means something. The tone must feel authentic, not scripted, as if the speaker is talking directly to you, not an audience.

The pacing should be slow and deliberate at the start, allowing the listener to feel the weight of each line, then build rhythm and power as the message unfolds. The energy must rise naturally — never shouting, but dripping with conviction and purpose.

Emotionally, the voice should carry a sense of experience, pain, and wisdom — like someone who’s seen life’s dark sides and still chose to rise. It should command respect through truth, not volume.

The goal: make the listener pause scrolling within the first 2 seconds, feel seen by line 3, and leave with chills by the end.

Tone Keywords:
Engaging, raw, cinematic, powerful, grounded, persuasive, emotionally resonant

Background pairing:
Cinematic ambience or slow-build motivational music — starting minimal, evolving into a powerful crescendo synced with the emotional peak of the voice. """,
                        max_retries=10, base_delay=1):
        """Generates audio from text using the Gemini API with exponential backoff."""
        print(f"🗣️  Generating audio with voice '{voice_name}'...")
        
        if audio_description:
            print(f"📝 Audio description: {audio_description}")
            prompt = f"Audio Description: {audio_description}\n\nText to speak: {text_to_speak}"
        else:
            prompt = text_to_speak

        generation_config = {
            "response_modalities": ["AUDIO"],
            "speech_config": {
                "voice_config": {
                    "prebuilt_voice_config": {
                        "voice_name": voice_name
                    }
                }
            }
        }

        for attempt in range(max_retries):
            try:
                response = self.client.generate_content(
                    contents=prompt,
                    generation_config=generation_config
                )
                
                audio_data = response.candidates[0].content.parts[0].inline_data.data
                
                self._save_wave_file(output_path, audio_data)
                return  # Success, exit the function

            except Exception as e:
                print(f"❌ An error occurred during API call (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt) + random.uniform(0, 1)
                    print(f"Retrying in {delay:.2f} seconds...")
                    time.sleep(delay)
                else:
                    print("❌ Max retries reached. Failed to generate audio.")
                    raise

