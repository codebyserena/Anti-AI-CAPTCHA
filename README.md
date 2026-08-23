# Anti-AI CAPTCHA System

A multi-layered video CAPTCHA system designed to resist automated attacks. Evaluated against five purpose-built attackers ranging from simple brute-force enumeration to a Gemini-powered agent with full human behavioral mimicry. Built as a group project at Trinity College Dublin.

## Highlights

Focused on my (Serena's) contribution to this group project:

- Built all five attacker models used to stress-test the CAPTCHA, from brute-force enumeration to a Gemini-powered agent with human-like typing, mouse movement, and reading-time simulation
- Researched fingerprinting methods and attempted to break the fingerprinting layer to identify real weaknesses
- Built the interoperability-focused attacker, testing whether defenses held across different browser and automation environments
- Tested every attacker against the CAPTCHA and fed weaknesses back into the defense design

## Overview

- Video-based CAPTCHA challenges with object counting
- Behavioral analysis tracking mouse movement, typing patterns, and interaction
- Progressive difficulty escalation to a secondary illusion CAPTCHA when behavior looks automated
- Five attackers, from brute force to AI-powered with full behavioral mimicry

## Team

Group project, Trinity College Dublin.

| Contributor | Focus |
|---|---|
| Tanya Tiwari | Behavioral analysis module (5-metric heuristic system), illusion CAPTCHA dataset, accessibility and WCAG research, primary report author |
| Serena Mendanha | All five attacker models, fingerprinting research, interoperability testing, weakness identification and recommendations |
| Roy Healy | Video CAPTCHA concept and implementation, ticketing use-case website, SSH tunnel and ngrok setup |
| Rakesh Lakshmanan | Instructional image component, initial application integration, brute-force attacker, bot-detection implementation |

## Prerequisites

- Python 3.8+
- pip
- Chrome or Chromium (for running the attackers)
- ChromeDriver matching your Chrome version

## Installation

Clone the repository:

```
git clone https://github.com/codebyserena/Anti-AI-CAPTCHA.git
cd Anti-AI-CAPTCHA
```

Main application environment:

```
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install flask flask-cors python-dotenv "pillow>=12.0.0"
```

Video generation requires Python 3.8 specifically:

```
python3.8 -m venv .venv
source .venv/bin/activate
pip install PyOpenGL pyglm PyOpenGL_accelerate imageio imageio-ffmpeg
```

Attacker dependencies:

```
pip install selenium opencv-python numpy requests mistralai google-generativeai python-dateutil
```

Install ChromeDriver:

```
# Ubuntu/Debian
sudo apt-get update && sudo apt-get install chromium-chromedriver

# macOS
brew install --cask chromedriver

# or download manually, matching your Chrome version:
# https://chromedriver.chromium.org/downloads
```

## Running the Application

```
source .venv/bin/activate
python run.py
```

Open `http://127.0.0.1:5000`. To use a different port:

```
flask --app app.run run --port 5001
```

## Video Dataset Generation

```
cd video-generation
python3.8 -m venv .venv
source .venv/bin/activate
pip install PyOpenGL pyglm PyOpenGL_accelerate imageio imageio-ffmpeg
python scene.py
```

Edit `scene.py` to configure `NUM_VIDEOS`, `VIDEO_LENGTH`, `FRAME_RATE`, `OBJECTS`, and `COLORS`. Output goes to `video-generation/output/`.

## Attackers

All attackers live in `attackers/`. Start the Flask app first. Attackers 2 through 5 need `MISTRAL_API_KEY` set, and attackers 3 through 5 also need `GOOGLE_API_KEY` (see Configuration).

| # | Attacker | Approach | Run |
|---|---|---|---|
| 1 | Brute Force | Tries every value 0 to 10 systematically | `python brute_force_attacker1.py <verify-url>` |
| 2 | OCR + OpenCV | Mistral OCR reads the question, OpenCV analyses the video | `python ocr_opencv_attacker2.py` |
| 3 | Gemini AI (basic) | Gemini 2.5 Flash analyses the video directly, no stealth | `python ocr_gemini_attacker3.py` |
| 4 | Gemini + anti-detection | Same as #3, plus hidden automation markers to evade bot detection | `python ocr_gemini_stealth_attacker4.py` |
| 5 | Gemini + full behavioral mimicry | Adds human-like typing, mouse movement, reading pauses, and form exploration | `python ocr_gemini_final_attacker5.py` |

## Configuration

`.env` in the project root:

```
FLASK_APP=app.run
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
HOST=127.0.0.1
PORT=5000
MAX_ATTEMPTS=3
SESSION_TIMEOUT=300
VIDEO_PATH=./videos/
MOUSE_MOVEMENT_THRESHOLD=10
TYPING_SPEED_THRESHOLD=50
VIDEO_INTERACTION_THRESHOLD=1
```

For attackers, set API keys as environment variables rather than hardcoding them in the scripts:

```
export MISTRAL_API_KEY="your_mistral_api_key"
export GOOGLE_API_KEY="your_google_gemini_api_key"
```

Get keys from [console.mistral.ai](https://console.mistral.ai/) and [makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey).

## License

This is a group project with four contributors. I haven't added an open source license here since it isn't mine alone to license, if you want to reuse this code, reach out and I can put you in touch with the team.

## Author

Serena Mendanha — [portfolio](https://serena-mendanha-portfolio.netlify.app) · [LinkedIn](https://www.linkedin.com/in/serena-mendanha/)
