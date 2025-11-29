import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

class ScriptGenerator:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("Gemini API key not found. Set GEMINI_API_KEY environment variable or pass api_key parameter.")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
    
    def generate_script(self, topic, duration_seconds=60, style="motivational"):
        prompt = f"""
        Create a compelling , engaging  ,  {duration_seconds}-second video script about "{topic}".
        
        Style: {style}
        
        Requirements:
        - Exactly {duration_seconds} seconds when read aloud (approximately {duration_seconds * 2.5} words)
        - Engaging hook in first 3 seconds
        - Clear narrative structure
        - Visual descriptions for each segment
        - Appropriate pacing for voiceover
        
        Format the output as:
        SCRIPT:
        [The script text here]
        
        VISUAL_PROMPTS:
        [Comma-separated list of visual prompts for stock footage, each 8-10 seconds]
          **keep the visual prompts to be as dark themed as possible**

        ESTIMATED_DURATION: {duration_seconds} seconds
        """
        
        try:
            response = self.model.generate_content(prompt)
            return self._parse_response(response.text)
        except Exception as e:
            print(f"Error generating script: {e}")
            return None


    # def generate_script(self, topic, duration_seconds=60, style="short_story"):
    #     prompt = f"""
    #     You are a master storyteller who writes short, emotionally engaging stories for all age groups.
    #     Create a {duration_seconds}-second story script based on the topic: "{topic}".

    #     🎯 Objective:
    #     - Instantly hook the audience within the first 5 seconds.
    #     - Maintain curiosity and emotional engagement throughout.
    #     - Include at least one unexpected twist or moment of surprise.
    #     - End with a satisfying or thought-provoking conclusion.

    #     🧠 Guidelines:
    #     - Target duration: {duration_seconds} seconds (≈ {int(duration_seconds * 2.5)} words total)
    #     - Tone/Style: {style}
    #     - Use simple, vivid, and cinematic language suitable for voiceover.
    #     - Include visual descriptions that help creators pair it with stock footage.
    #     - Keep pacing natural and suspenseful — every sentence should move the story forward.

    #     📄 Format the output as:

    #     SCRIPT:
    #     [Full story script written for voiceover — emotionally rich, paced for timing]

    #     VISUAL_PROMPTS:
    #     [Comma-separated list of 7–10 visual scene ideas matching story flow]
    #     **keep the visual prompts to be as dark themed as possible**

    #     ESTIMATED_DURATION: {duration_seconds} seconds
    #     """

    #     try:
    #         response = self.model.generate_content(prompt)
    #         return self._parse_response(response.text)
    #     except Exception as e:
    #         print(f"Error generating story script: {e}")
    #         return None

    
    def _parse_response(self, response_text):
        lines = response_text.split('\n')
        script_lines = []
        visual_prompts = []
        
        current_section = None
        
        for line in lines:
            line = line.strip()
            if line.startswith('SCRIPT:'):
                current_section = 'script'
                continue
            elif line.startswith('VISUAL_PROMPTS:'):
                current_section = 'visual'
                continue
            elif line.startswith('ESTIMATED_DURATION:'):
                current_section = None
                continue
            
            if current_section == 'script' and line:
                script_lines.append(line)
            elif current_section == 'visual' and line:
                if ',' in line:
                    visual_prompts.extend([p.strip() for p in line.split(',') if p.strip()])
                else:
                    visual_prompts.append(line)
        
        return {
            'script': ' '.join(script_lines),
            'visual_prompts': visual_prompts,
            'word_count': len(' '.join(script_lines).split())
        }

if __name__ == "__main__":
    generator = ScriptGenerator()
    
    topic = input("Enter video topic: ").strip() or "achieving success through perseverance"
    duration = int(input("Enter duration in seconds (default 60): ") or 60)
    style = input("Enter style (motivational/educational/entertaining): ").strip() or "motivational"
    
    result = generator.generate_script(topic, duration, style)
    
    if result:
        print(f"\n{'='*50}")
        print(f"GENERATED SCRIPT ({result['word_count']} words):")
        print('='*50)
        print(result['script'])
        print(f"\n{'='*30}")
        print("VISUAL PROMPTS:")
        print('='*30)
        for i, prompt in enumerate(result['visual_prompts'], 1):
            print(f"{i}. {prompt}")
    else:
        print("Failed to generate script. Please check your API key and try again.")