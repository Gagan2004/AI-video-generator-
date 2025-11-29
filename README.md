# AI-Powered Short-Form Video Generator

This project automates the creation of short-form videos by leveraging AI for script generation, text-to-speech for voiceovers, and stock footage APIs for visuals. The entire process, from content creation to final video compilation, is streamlined into a series of Python scripts and a modern Desktop Application.

## Overview

The core of this project is a pipeline that takes a simple topic and generates a complete video with a script, voiceover, and relevant background footage. It's designed to be modular, allowing users to run parts of the pipeline independently or execute the full end-to-end video creation process.

## Features

-   **Modern Desktop GUI:** A professional, dark-themed desktop application built with CustomTkinter for easy interaction.
-   **AI Script Generation:** Utilizes the Google Gemini API to create engaging video scripts based on a given topic, duration, and style.
-   **Automatic Voiceovers:** Employs Google Text-to-Speech (gTTS) to generate clear and natural-sounding voiceovers from the script.
-   **Stock Footage Sourcing:** Fetches high-quality, relevant stock videos from Pexels using the Pexels API.
-   **Automated Video Editing:** Compiles the voiceover and downloaded video clips into a final, synchronized video file using OpenCV.
-   **Bulk Generation:** Supports batch processing of multiple video topics from a text file.
-   **Modular & Customizable:** The project is broken down into individual modules for each step of the process.

## Core Technologies

-   **Frontend:** CustomTkinter (Python GUI)
-   **AI Script Generation:** Google Gemini
-   **Voiceover:** gTTS (Google Text-to-Speech)
-   **Stock Footage:** Pexels API
-   **Video Editing:** OpenCV
-   **Dependency Management:** pip / uv

---

## Getting Started

Follow these instructions to set up and run the project on your local machine.

### 1. Prerequisites

-   Python 3.x
-   pip (Python package installer) or uv (fast Python package installer)

### 2. Setup and Installation

**a. Clone the Repository**

```bash
git clone https://github.com/your-username/pexels-media-downloader.git
cd pexels-media-downloader
```

**b. Create and Activate Virtual Environment**

It is recommended to use a virtual environment to manage dependencies.

Using venv (standard Python):
```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate
```

Using uv (faster):
```bash
# Create virtual environment
uv venv

# Activate on Windows
.venv\Scripts\activate

# Activate on macOS/Linux
source .venv/bin/activate
```

**c. Install Dependencies**

Install the required Python packages using the `requirements.txt` file.

Using pip:
```bash
pip install -r requirements.txt
```

Using uv (recommended):
```bash
uv pip install -r requirements.txt
```

**d. Configure Environment Variables**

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

### 1. Desktop Application (Recommended)

The easiest way to use the tool is via the modern desktop interface.

**Usage:**

Double-click the `run_app.bat` file in the project folder.

OR run via terminal:
```bash
.\run_app.bat
```

**Features:**
*   **Single Video:** Enter a topic, select style/duration, and generate.
*   **Bulk Generate:** Process a list of topics from `topics.txt`.
*   **Live Console:** View generation progress directly in the app.

### 2. Command Line Scripts

You can still run individual scripts for specific tasks.

#### a. `complete_pipeline.py` - Full End-to-End Video Creation

This is the main CLI script that automates the entire video creation process.

```bash
python complete_pipeline.py
```

#### b. `bulk_video_generator.py` - Bulk Video Generation

Generate multiple videos based on a list of topics provided in `topics.txt`.

```bash
python bulk_video_generator.py
```

#### c. `simple_pipeline.py` - Content Generation Only

Generates script and voiceover, and downloads footage, but does not compile the final video.

```bash
python simple_pipeline.py
```