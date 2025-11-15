#!/usr/bin/env python3

import os
from complete_pipeline import CompletePipeline

def parse_topics_file(filename="topics.txt"):
    """
    Parses a file containing topics and styles.
    
    Expected format: "Topic one - style, Topic two – style"
    
    Args:
        filename (str): The name of the file to parse.
        
    Returns:
        list: A list of dictionaries, each with a 'topic' and 'style'.
    """
    if not os.path.exists(filename):
        print(f"Error: Topics file '{filename}' not found.")
        print("Please create it with topics in the format: 'Topic one - style, Topic two - style'")
        return []
        
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read().strip()
    
    if not content:
        print(f"Warning: '{filename}' is empty.")
        return []
        
    # Normalize dashes and split by comma
    content = content.replace('–', '-')
    topic_entries = [item.strip() for item in content.split(',')]
    parsed_topics = []
    
    for entry in topic_entries:
        if '-' in entry:
            topic, style = [part.strip() for part in entry.rsplit('-', 1)]
            parsed_topics.append({'topic': topic, 'style': style.lower()})
        else:
            print(f"Warning: Skipping invalid entry '{entry}'. Format should be 'Topic - style'.")
            
    return parsed_topics

def run_bulk_generation():
    """
    Runs the bulk video generation process.
    """
    print("Starting bulk video generation...")
    print("="*60)
    
    topics_to_process = parse_topics_file()
    
    if not topics_to_process:
        print("No valid topics found to process. Exiting.")
        return
        
    pipeline = CompletePipeline()
    
    total_videos = len(topics_to_process)
    success_count = 0
    failure_count = 0
    
    for i, video_info in enumerate(topics_to_process, 1):
        topic = video_info['topic']
        style = video_info['style']
        
        print(f"\n--- Processing video {i}/{total_videos} ---")
        print(f"Topic: {topic}")
        print(f"Style: {style}")
        print("-"*(len(topic) + 8))
        
        try:
            result = pipeline.generate_complete_video(
                topic=topic,
                style=style,
                duration=30,  # Default duration for bulk mode
                videos_per_prompt=1, # Default videos per prompt
                use_slideshow=False # Default to slideshow for consistency
            )
            
            if result.get('success'):
                print(f"\nSuccessfully generated video for '{topic}'")
                success_count += 1
            else:
                print(f"\nFailed to generate video for '{topic}'")
                failure_count += 1
                
        except Exception as e:
            print(f"\nAn unexpected error occurred while processing '{topic}': {e}")
            failure_count += 1
            
    print("\n" + "="*60)
    print("Bulk Video Generation Complete")
    print(f"Total videos processed: {total_videos}")
    print(f"Successful: {success_count}")
    print(f"Failed: {failure_count}")
    print("="*60)

if __name__ == "__main__":
    run_bulk_generation()
