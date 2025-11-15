import os
import re
import requests

# Set up your API key
PEXELS_API_KEY = 'qYMVd9D9iB4XjEl3SL5hLtyEEEoSxmUyvgn7q7hlCUz0r54TkS1UpW9R'                           #ENTER your PEXEL API KEY
HEADERS = {'Authorization': PEXELS_API_KEY}
DOWNLOAD_FOLDER = 'downloads'

# Your single input string with numbered prompts

# each prompt must be either spearated by commas or
# be preceded with a number with a dot and a space  e.g. "1. MAN WALKING IN FOREST"

input_string = """


A diverse group of young professionals collaborating in a modern, sunlit office space, laughing and high-fiving,

A wide shot of a person standing on a mountain peak at sunrise with their arms outstretched,

A slow-motion shot of a runner finishing a race, with their face full of determination and triumph,

A time-lapse of a city's skyline from day to night, showcasing the hustle and energy of urban life,

A diverse family walking through a field or park on a sunny day, holding hands and smiling,

A macro shot of a single plant sprout pushing its way through the soil,





"""

# def parse_prompts(text):
#     # Extract prompts from numbered list
#     matches = re.findall(r"(\d+)\.\s+(.*)", text)
#     return [(int(num), prompt.strip()) for num, prompt in matches]




def parse_prompts(text):
    # Extract numbered items using regex
    numbered = [match.strip() for _, match in re.findall(r"(\d+)\.\s+(.*?)(?=\d+\.|$)", text)]

    # Extract all comma-separated segments
    comma_parts = [part.strip() for part in text.split(',') if part.strip()]

    # Combine both lists and remove duplicates while preserving order
    seen = set()
    result = []
    for item in numbered + comma_parts:
        if item not in seen:
            seen.add(item)
            result.append(item)

    return result


orientation ='portrait'  # You can change this to 'landscape' or 'square' as needed


def search_and_download(prompt_num, prompt, media_type='image', count=1):
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
    url = f"https://api.pexels.com/v1/search?query={prompt}&per_page={count}" if media_type == 'image' else \
          f"https://api.pexels.com/videos/search?query={prompt}&per_page={count}&orientation={orientation}"

    response = requests.get(url, headers=HEADERS)
    data = response.json()

    results = data.get('photos' if media_type == 'image' else 'videos', [])

    for idx, item in enumerate(results):
        if media_type == 'image':
            file_url = item['src']['original']
            file_ext = 'jpg'
        else:
            file_url = item['video_files'][0]['link']
            file_ext = 'mp4'

        filename = f"{prompt_num}_{prompt.replace(' ', '_')}_{idx}.{file_ext}"
        filepath = os.path.join(DOWNLOAD_FOLDER, filename)

        file_data = requests.get(file_url).content
        with open(filepath, 'wb') as f:
            f.write(file_data)

        print(f"Downloaded: {filename}")

# Run the bot
prompts = parse_prompts(input_string)
for num, prompt in enumerate(prompts):
    search_and_download(num, prompt, media_type='video', count=3)  # You can change 'image' to 'video' , 
                                                                    #change count to number of images you wanna generate
