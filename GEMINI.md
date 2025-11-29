
# Project Overview

This project is an AI-powered video creation tool that automates the entire process of generating short-form videos. It leverages the Gemini API to generate video scripts, Google's Text-to-Speech (gTTS) for voiceovers, and the Pexels API for sourcing stock footage. The final videos are then compiled using OpenCV.

The project is structured around a series of Python scripts that can be run independently or as part of a complete pipeline.

**Core Technologies:**

*   **AI Script Generation:** Google Gemini
*   **Voiceover:** gTTS
*   **Stock Footage:** Pexels API
*   **Video Editing:** OpenCV
*   **Dependency Management:** pip

# Building and Running

## 1. Setup

### a. Clone the Repository

```bash
git clone https://github.com/your-username/pexels-media-downloader.git
cd pexels-media-downloader
```

### b. Install Requirements

```bash
pip install -r requirements.txt
```

### c. Environment Variables

Create a `.env` file in the root of the project and add the following:

```
PEXELS_API_KEY="YOUR_PEXELS_API_KEY"
GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

## 2. Running the Pipelines

There are three main ways to use this project:

### a. `start.py` - Simple Pexels Downloader

This script allows you to download videos from Pexels based on a list of prompts.

**Usage:**

1.  Open `start.py` and edit the `input_string` variable with your desired prompts.
2.  Run the script:

```bash
python start.py
```

### b. `simple_pipeline.py` - Content Generation

This script generates a video script and voiceover, and downloads the necessary stock footage without combining them.

**Usage:**

```bash
python simple_pipeline.py
```

The script will prompt you for a topic, duration, and style.

### c. `complete_pipeline.py` - Full Video Creation

This is the main script that automates the entire video creation process from start to finish.

**Usage:**

```bash
python complete_pipeline.py
```

The script will prompt you for a topic, duration, and style, and will output a final video file in the `final_videos` directory.

# Development Conventions

*   **Code Style:** The project follows the general PEP 8 style guidelines for Python.
*   **Modularity:** The project is broken down into several single-purpose modules (e.g., `script_generator.py`, `voice_generator.py`, `video_downloader.py`).
*   **Pipelines:** The `simple_pipeline.py` and `complete_pipeline.py` scripts demonstrate how to orchestrate the different modules to achieve a larger goal.
*   **Configuration:** API keys and other sensitive information are managed through a `.env` file.
