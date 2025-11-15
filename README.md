# AI-Powered Short-Form Video Generator

This project automates the creation of short-form videos by leveraging AI for script generation, text-to-speech for voiceovers, and stock footage APIs for visuals. The entire process, from content creation to final video compilation, is streamlined into a series of Python scripts.

## Overview

The core of this project is a pipeline that takes a simple topic and generates a complete video with a script, voiceover, and relevant background footage. It's designed to be modular, allowing users to run parts of the pipeline independently or execute the full end-to-end video creation process.

## Features

-   **AI Script Generation:** Utilizes the Google Gemini API to create engaging video scripts based on a given topic, duration, and style.
-   **Automatic Voiceovers:** Employs Google Text-to-Speech (gTTS) to generate clear and natural-sounding voiceovers from the script.
-   **Stock Footage Sourcing:** Fetches high-quality, relevant stock videos from Pexels using the Pexels API.
-   **Automated Video Editing:** Compiles the voiceover and downloaded video clips into a final, synchronized video file using OpenCV.
-   **Modular & Customizable:** The project is broken down into individual modules for each step of the process, making it easy to customize or use specific functionalities.

## Core Technologies

-   **AI Script Generation:** Google Gemini
-   **Voiceover:** gTTS (Google Text-to-Speech)
-   **Stock Footage:** Pexels API
-   **Video Editing:** OpenCV
-   **Dependency Management:** pip

---

## Getting Started

Follow these instructions to set up and run the project on your local machine.

### 1. Prerequisites

-   Python 3.x
-   pip (Python package installer)

### 2. Setup and Installation

**a. Clone the Repository**

```bash
git clone https://github.com/your-username/pexels-media-downloader.git
cd pexels-media-downloader
```

**b. Install Dependencies**

Install the required Python packages using the `requirements.txt` file.

```bash
pip install -r requirements.txt
```

**c. Configure Environment Variables**

You'll need API keys for the Pexels and Gemini services.

1.  Create a new file named `.env` in the root directory of the project.
2.  Copy the contents of `.env.example` into your new `.env` file.
3.  Add your API keys to the `.env` file:

```
PEXELS_API_KEY="YOUR_PEXELS_API_KEY"
GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

---

## How to Use

This project offers several scripts depending on your needs.

### a. `start.py` - Simple Pexels Downloader

This script is a straightforward tool for downloading videos from Pexels based on a list of search queries.

**Usage:**

1.  Open the `start.py` file and modify the `input_string` variable with your desired search terms (separated by newlines).
2.  Run the script from your terminal:

```bash
python start.py
```

### b. `simple_pipeline.py` - Content Generation Only

This script runs the content generation part of the pipeline: it creates a video script, generates a voiceover, and downloads the necessary stock footage without combining them into a final video. This is useful if you want to edit the video manually.

**Usage:**

```bash
python simple_pipeline.py
```

The script will prompt you to enter a topic, desired duration, and a style for the video. The output files (script, audio, and video clips) will be saved in their respective directories (`pipeline_output`, `audio_output`, `downloads`).

### c. `complete_pipeline.py` - Full End-to-End Video Creation

This is the main script that automates the entire video creation process. It handles everything from script generation to final video compilation.

**Usage:**

```bash
python complete_pipeline.py
```

The script will prompt you for a topic, duration, and style. The final, edited video will be saved in the `final_videos` directory.

### d. `bulk_video_generator.py` - Bulk Video Generation

This script allows you to generate multiple videos based on a list of topics provided in a text file.

**Usage:**

1.  Prepare a `topics.txt` file in the root directory, with each topic on a new line.
2.  Run the script from your terminal:

```bash
python bulk_video_generator.py
```

The script will process each topic, generating a complete video for each, and saving them in the `final_videos` directory.