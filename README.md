# Anti-AI CAPTCHA System

A comprehensive video-based CAPTCHA system with behavioral analysis and five different automated attackers to test security robustness.

---
## Contributions

| **Name** | **Student No.** | **Contributions** |
|---|---:|---|
| Tanya Tiwari | 21334783 | <ul><li>Complete ownership of behavioral analysis module (5-metric heuristic system).</li><li>Created illusion CAPTCHA dataset (10 illusions) and the initial implementation.</li><li>Primary report author with focus on accessibility and human-centered design.</li><li>Research on WCAG standards, behavioral biometrics, and Irish ticketing regulations.</li><li>Responsible for the presentation development.</li><li>Testing and threshold tuning across all defense layers.</li></ul> |
| Serena Mendanha | 25333134 | <ul><li>Developed all five attacker models and the interoperability attacker.</li><li>Helped conceptualize the CAPTCHA and contributed to the core use case.</li><li>Tested attackers against the CAPTCHA, identified system weaknesses, and provided recommendations to improve and strengthen the CAPTCHA.</li><li>Researched fingerprinting methods and attempted to break the fingerprinting layer.</li><li>Developed the interoperability-focused attacker, ensuring cross-system compatibility and identifying weaknesses across multiple environments.</li></ul> |
| Roy Healy | 21364850 | <ul><li>Provided multiple ideas for captcha including selected primary captcha.</li><li>Developed the Video Captcha.</li><li>Made the website use the use-case of Ticketing for cultural events.</li><li>Made the website’s shop page.</li><li>Established the SSH tunnel and ngrok setup.</li></ul> |
| 
| Rakesh Lakshmanan |        25337471 | <ul><li>Developed the instructional image component for the CAPTCHA system.</li><li>Led the initial application development by integrating all components into the system.</li><li>Developed the brute force attacker.</li><li>Implemented the bot-detection functionality within the CAPTCHA solution.</li><li>Conducted testing against various attack scenarios to enhance the bot-detection module.</li></ul>  |
---
## Overview

This project implements a multi-layered video CAPTCHA system designed to resist automated attacks. It includes:

- **Video-based CAPTCHA challenges** with object counting
- **Behavioral analysis** tracking mouse movements, typing patterns, and interaction
- **Progressive difficulty escalation** to secondary illusion CAPTCHAs
- **Five sophisticated attackers** ranging from brute force to AI-powered with behavioral mimicry

---

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- Chrome/Chromium browser (for attackers)
- ChromeDriver (matching your Chrome version)

---

## Installation

### 1. Clone the Repository
-- unzip the zip file
```bash
cd anti-ai-captcha-system
```

### 2. Set Up Python Virtual Environment

#### For the Main Application:
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

#### For Video Generation (Python 3.8 specific):
```bash
python3.8 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies

#### Main Application Dependencies:
```bash
pip install flask
pip install flask-cors
pip install python-dotenv
pip install pillow>=12.0.0
```

#### Video Generation Dependencies:
```bash
pip install PyOpenGL
pip install pyglm
pip install PyOpenGL_accelerate
pip install imageio
pip install imageio-ffmpeg
```

#### Attacker Dependencies:
```bash
# Core automation
pip install selenium

# OCR + Computer Vision (Attacker #2)
pip install opencv-python
pip install numpy
pip install requests

# AI-powered attackers (#3, #4, #5)
pip install mistralai
pip install google-generativeai

# Additional utilities
pip install python-dateutil
```

### 4. Install ChromeDriver (for Attackers)
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install chromium-chromedriver

# macOS (using Homebrew)
brew install --cask chromedriver

# Or download manually from:
# https://chromedriver.chromium.org/downloads
# Make sure version matches your Chrome browser
```

---

## Running the Application

### Start the Flask Development Server

```bash
# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Run the Flask application
flask --app app.run run

# Alternative method
python -m flask --app app.run run

# Alternative method
python run.py
```

**Expected Output:**
```
 * Serving Flask app 'app.run'
 * Debug mode: off
WARNING: This is a development server. Do not use it in production.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

### Access the Application

Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

or

```
http://localhost:5000
```

### Custom Port (Optional)

To run on a different port:
```bash
flask --app app.run run --port 5001
```

---

## Video Dataset Generation

The video generation system creates random CAPTCHA videos with different objects, colors, and movements.

### Navigate to Video Generation Directory
```bash
cd video-generation
```

### Activate Python 3.8 Virtual Environment
```bash
python3.8 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Install Video Generation Dependencies
```bash
pip install PyOpenGL pyglm PyOpenGL_accelerate imageio imageio-ffmpeg
```

### Generate Videos
```bash
python scene.py
```

### Configuration Options

You can modify `scene.py` to customize video generation:

```python
# Example configuration in scene.py
NUM_VIDEOS = 100           # Number of videos to generate
VIDEO_LENGTH = 10          # Duration in seconds
FRAME_RATE = 30           # Frames per second
OBJECTS = ['cube', 'sphere', 'cylinder']
COLORS = ['red', 'green', 'blue', 'yellow']
```

### Output Location

Generated videos will be saved to:
```
video-generation/output/
├── video_001.mp4
├── video_002.mp4
├── ...
└── video_100.mp4
```

### Verify Generation

Check that videos were created successfully:
```bash
ls -lh output/
```

---

## Running the Attackers

All attackers are located in the `attackers/` directory. Make sure the Flask application is running before launching any attacker.

### Prerequisites for All Attackers

1. **Start the Flask application** (see "Running the Application" section)
2. **Activate virtual environment** with all dependencies installed
3. **Ensure ChromeDriver is installed** and in your PATH

### Attacker #1: Brute Force

**Description:** Tries all possible answers (0-10) systematically.

```bash
cd attackers
python brute_force_attacker1.py http://127.0.0.1:5000/verify
```

**Alternative URLs:**
```bash
# Using localhost
python brute_force_attacker1.py http://localhost:5000/verify

# Using custom port
python brute_force_attacker1.py http://127.0.0.1:5001/verify

# Using network IP (if running on different machine)
python brute_force_attacker1.py http://192.168.1.100:5000/verify
```

**Expected Output:**
```
[*] Starting brute force attack on: http://127.0.0.1:5000/verify
[*] Strategy: Try each value 0-10 exactly once (no repeats)
============================================================
[*] Browser opened successfully
[*] Waiting for page to load...
[*] Attack order (randomized): [7, 2, 9, 0, 4, 1, 8, 3, 6, 5, 10]
============================================================

============================================================
[*] ATTEMPT #1/11
[*] Trying value: 7
...
```

---

### Attacker #2: OCR + OpenCV

**Description:** Uses Mistral OCR to read questions and OpenCV to analyze video content.

```bash
cd attackers
python ocr_opencv_attacker2.py
```

**Prerequisites:**
- Mistral API key (set in script or environment variable)
- OpenCV and numpy installed

**Configuration:**
Edit the script to add your API key:
```python
MISTRAL_API_KEY = "your_mistral_api_key_here"
```

**Expected Output:**
```
Starting CAPTCHA attack...
Page loaded successfully
Filling login credentials...
Image captcha detected
Saved captcha image to: downloaded_images/captcha_screenshot_20250104T120000Z.png
Extracting text with Mistral OCR...
EXTRACTED CAPTCHA TEXT (Mistral OCR):
How many green cubes are in this video?
====================================
Video captcha detected
Video captcha downloaded successfully!
Starting video analysis with OpenCV...
VIDEO CAPTCHA ANALYSIS RESULT:
OpenCV Answer: 7
====================================
```

---

### Attacker #3: Gemini AI (Basic)

**Description:** Uses Google Gemini 2.5 Flash AI for video analysis with no behavioral mimicry.

```bash
cd attackers
python ocr_gemini_attacker3.py
```

**Prerequisites:**
- Mistral API key
- Google Gemini API key

**Configuration:**
Edit the script to add your API keys:
```python
MISTRAL_API_KEY = "your_mistral_api_key_here"
GOOGLE_API_KEY = "your_google_gemini_api_key_here"
```

**Expected Output:**
```
Image captcha detected
Successfully saved captcha image to: downloaded_images/captcha_screenshot_20250104T120000Z.png
Video captcha detected
Video captcha downloaded successfully!
Analyzing video with Gemini: downloaded_videos/captcha_video_20250104T120000Z.mp4
Video analysis completed successfully!
==================================================
VIDEO CAPTCHA ANALYSIS RESULT:
7
==================================================
Extracted numerical answer: 7
Trying answers: [7, 8, 6]

Attempt 1/3: Trying answer: 7
Result: ✓ CAPTCHA solved successfully!
```

---

### Attacker #4: Gemini + Anti-Detection (Stealth)

**Description:** Same as Attacker #3 but with hidden automation markers to bypass bot detection.

```bash
cd attackers
python ocr_gemini_stealth_attacker4.py
```

**Prerequisites:**
- Same as Attacker #3 (Mistral + Gemini API keys)

**Key Difference:**
- Hides `navigator.webdriver` property
- Disables automation extensions
- Removes automation command-line flags

**Configuration:**
```python
MISTRAL_API_KEY = "your_mistral_api_key_here"
GOOGLE_API_KEY = "your_google_gemini_api_key_here"
```

**Expected Output:**
Similar to Attacker #3, but with additional stealth indicators:
```
Stealth mode enabled
Webdriver property hidden
Automation markers removed
[Continues with normal attack flow...]
```

---

### Attacker #5: Gemini + Full Behavioral Mimicry

**Description:** Ultimate attacker with AI analysis plus complete human behavior simulation.

```bash
cd attackers
python ocr_gemini_final_attacker5.py
```

**Prerequisites:**
- Same as Attacker #3/#4 (Mistral + Gemini API keys)

**Features:**
- ✓ Human-like typing with variable speed and typos
- ✓ Realistic mouse movements (300+ movements)
- ✓ Video interaction simulation (4-8 clicks)
- ✓ Reading time simulation (3-6 seconds)
- ✓ Form exploration behaviors

**Configuration:**
```python
MISTRAL_API_KEY = "your_mistral_api_key_here"
GOOGLE_API_KEY = "your_google_gemini_api_key_here"
```

**Expected Output:**
```
Simulating initial page exploration...
Typing email...
Typing password...
Waiting for captcha to load...
Image captcha detected
Simulating reading time...
Video captcha detected
Enhanced video interaction...
  - Click on video area
  - Click on video area
  - Play/pause interaction
[Continues with realistic human-like timing...]
```

### Quick Command Reference

```bash
# Attacker #1 - Brute Force (requires URL parameter)
python brute_force_attacker1.py http://127.0.0.1:5000/verify

# Attacker #2 - OCR + OpenCV
python ocr_opencv_attacker2.py

# Attacker #3 - Gemini AI (Basic)
python ocr_gemini_attacker3.py

# Attacker #4 - Gemini + Anti-Detection
python ocr_gemini_stealth_attacker4.py

# Attacker #5 - Gemini + Full Behavioral Mimicry
python ocr_gemini_final_attacker5.py
```

---

## Configuration

### Application Configuration

Create a `.env` file in the root directory:

```bash
# Flask Configuration
FLASK_APP=app.run
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

# Server Configuration
HOST=127.0.0.1
PORT=5000

# CAPTCHA Settings
MAX_ATTEMPTS=3
SESSION_TIMEOUT=300
VIDEO_PATH=./videos/

# Behavioral Analysis Thresholds
MOUSE_MOVEMENT_THRESHOLD=10
TYPING_SPEED_THRESHOLD=50
VIDEO_INTERACTION_THRESHOLD=1
```

### API Keys Configuration

For attackers, you can set API keys via environment variables:

```bash
# Create .env file in attackers/ directory
export MISTRAL_API_KEY="your_mistral_api_key"
export GOOGLE_API_KEY="your_google_gemini_api_key"
```

Or edit directly in each attacker script:
```python
MISTRAL_API_KEY = "your_mistral_api_key_here"
GOOGLE_API_KEY = "your_google_gemini_api_key_here"
```

### Obtaining API Keys

**Mistral AI:**
1. Visit: https://console.mistral.ai/
2. Create an account
3. Navigate to API Keys section
4. Generate new API key

**Google Gemini:**
1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the generated key

---

## Authors

From Trinity College Dublin

- Tanya Tiwari
- Roy Healy
- Serena Mendanha
- Rakesh Lakshmanan

---
# Anti-AI-CAPTCHA-
