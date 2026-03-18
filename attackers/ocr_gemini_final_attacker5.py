# Author: Serena Mendanha
# selenium_script_fixed.py
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
import time
import os
from datetime import datetime, timezone
import base64
import requests
import urllib.parse
from mistralai import Mistral
from google import genai
from google.genai import types
import re
import random
import math

# -----------------------------
# API Configuration
# -----------------------------
MISTRAL_API_KEY = "5vUC30Yus4tE8Rw7zgXR5bPBL0OAQxQa"
GOOGLE_API_KEY = "AIzaSyAOrJ8t9gEauNotpMNvgiLn-8PVoXzguI0"

# Initialize clients
mistral_client = Mistral(api_key=MISTRAL_API_KEY) if MISTRAL_API_KEY else None
google_client = genai.Client(api_key=GOOGLE_API_KEY) if GOOGLE_API_KEY else None


# -----------------------------
# Enhanced Human Behavior Simulation
# -----------------------------
def human_like_delay(min_seconds=0.5, max_seconds=2.0):
    """Random delay to simulate human thinking/reading time"""
    time.sleep(random.uniform(min_seconds, max_seconds))


def human_like_typing(element, text, min_delay=0.08, max_delay=0.3):
    """Type text with random delays between characters and occasional mistakes"""
    # Click on element with human-like approach
    slow_move_to_element(element)
    human_like_delay(0.3, 0.8)
    element.click()
    human_like_delay(0.2, 0.5)

    # Occasionally clear field like a human
    if random.random() < 0.3:
        element.send_keys(Keys.CONTROL + 'a')
        human_like_delay(0.1, 0.3)
        element.send_keys(Keys.BACKSPACE)
        human_like_delay(0.2, 0.5)

    for i, char in enumerate(text):
        element.send_keys(char)
        # Variable typing speed - sometimes faster, sometimes slower
        if i % random.randint(2, 5) == 0:
            time.sleep(random.uniform(0.1, 0.4))  # Longer pause occasionally
        else:
            time.sleep(random.uniform(min_delay, max_delay))

        # Occasionally make and correct a typo (5% chance)
        if random.random() < 0.05:
            wrong_char = random.choice('asdfjkl;')
            element.send_keys(wrong_char)
            human_like_delay(0.1, 0.2)
            element.send_keys(Keys.BACKSPACE)
            human_like_delay(0.1, 0.2)

    # Final random delay after typing
    human_like_delay(0.2, 0.5)


def slow_move_to_element(element, min_duration=0.5, max_duration=1.5):
    """Move to element with realistic human cursor speed"""
    try:
        actions = ActionChains(driver)
        # Move to element with variable speed
        duration = random.uniform(min_duration, max_duration)
        actions.move_to_element(element)
        actions.pause(duration)
        actions.perform()
    except:
        pass


def enhanced_mouse_movement():
    """Generate more realistic mouse movements with variable speed"""
    try:
        actions = ActionChains(driver)
        body = driver.find_element(By.TAG_NAME, "body")

        # More movements with variable speed
        movements = random.randint(5, 12)
        for i in range(movements):
            x_offset = random.randint(-80, 80)
            y_offset = random.randint(-80, 80)

            # Variable movement speed
            move_duration = random.uniform(0.3, 1.2)

            actions.move_by_offset(x_offset, y_offset)
            actions.pause(move_duration)

            # Occasionally click randomly (30% chance)
            if random.random() < 0.3:
                actions.click()
                actions.pause(random.uniform(0.1, 0.3))

        # Return to body
        actions.move_to_element(body)
        actions.pause(random.uniform(0.2, 0.5))
        actions.perform()

        # Additional random clicks on page
        if random.random() < 0.4:
            actions2 = ActionChains(driver)
            actions2.move_to_element_with_offset(body,
                                                 random.randint(50, 300),
                                                 random.randint(50, 200))
            actions2.click()
            actions2.pause(random.uniform(0.1, 0.3))
            actions2.perform()

    except Exception as e:
        print(f"Mouse movement error: {e}")


def simulate_reading_time(seconds=4):
    """Simulate time spent reading content with more interactions"""
    start_time = time.time()
    interaction_count = 0

    while time.time() - start_time < seconds:
        human_like_delay(0.5, 1.5)

        # More frequent interactions while "reading"
        if random.random() < 0.4 and interaction_count < 3:
            try:
                # Small scrolls
                scroll_amount = random.randint(20, 80)
                driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
                interaction_count += 1
            except:
                pass


def enhanced_video_interaction():
    """Enhanced video interaction with more realistic behavior"""
    try:
        video_element = driver.find_element(By.TAG_NAME, "video")
        actions = ActionChains(driver)

        # More extensive interaction with video
        interactions = random.randint(4, 8)
        print(f"Simulating {interactions} video interactions...")

        for i in range(interactions):
            # Move around video area
            offset_x = random.randint(-100, 100)
            offset_y = random.randint(-100, 100)

            actions.move_to_element(video_element)
            actions.move_by_offset(offset_x, offset_y)
            actions.pause(random.uniform(0.3, 1.0))

            # More frequent clicks (50% chance)
            if random.random() < 0.5:
                actions.click()
                print("  - Click on video area")

            actions.pause(random.uniform(0.2, 0.8))

        actions.perform()

        # Additional: simulate play/pause behavior
        if random.random() < 0.6:
            try:
                # Click slightly different positions for play/pause
                actions2 = ActionChains(driver)
                actions2.move_to_element_with_offset(video_element,
                                                     random.randint(10, 50),
                                                     random.randint(10, 30))
                actions2.click()
                actions2.pause(random.uniform(0.2, 0.5))
                actions2.perform()
                print("  - Play/pause interaction")
            except:
                pass

    except Exception as e:
        print(f"Video interaction error: {e}")


def simulate_form_interaction():
    """Simulate additional form interactions like tabbing between fields"""
    try:
        actions = ActionChains(driver)
        # Tab through form fields like a human
        for _ in range(random.randint(1, 3)):
            actions.send_keys(Keys.TAB)
            actions.pause(random.uniform(0.2, 0.5))
        actions.perform()
    except:
        pass


def human_like_scroll():
    """Simulate human-like scrolling patterns"""
    try:
        # Random scrolls with variable speed and direction
        scrolls = random.randint(2, 5)
        for _ in range(scrolls):
            scroll_amount = random.randint(50, 200) * random.choice([-1, 1])
            scroll_duration = random.uniform(0.3, 1.0)

            # Smooth scroll
            driver.execute_script(f"""
                window.scrollBy({{
                    top: {scroll_amount},
                    left: 0,
                    behavior: 'smooth'
                }});
            """)
            time.sleep(scroll_duration)
    except:
        pass


def extract_text_from_image(image_path):
    """Extract text from image using Mistral OCR"""
    if not mistral_client:
        print("Mistral API key not configured. Skipping OCR.")
        return None

    try:
        print(f"Extracting text from image: {image_path}")

        # Step 1: Upload the image to Mistral
        with open(image_path, "rb") as image_file:
            uploaded_image = mistral_client.files.upload(
                file={
                    "file_name": os.path.basename(image_path),
                    "content": image_file.read(),
                },
                purpose="ocr"
            )
        print(f"Uploaded image file ID: {uploaded_image.id}")

        # Step 2: Get a signed URL for the uploaded file
        signed_url = mistral_client.files.get_signed_url(file_id=uploaded_image.id)
        print(f"Signed URL obtained")

        # Step 3: Use the signed URL for OCR processing
        ocr_response = mistral_client.ocr.process(
            model="mistral-ocr-latest",
            document={
                "type": "document_url",
                "document_url": signed_url.url,
            }
        )

        # Step 4: Extract text from OCR response
        extracted_text = ""
        for page in ocr_response.pages:
            extracted_text += page.markdown

        print("OCR extraction completed successfully!")
        return extracted_text.strip()

    except Exception as e:
        print(f"Error in OCR processing: {repr(e)}")
        return None


def analyze_video_with_gemini(video_path,
                              instruction="Count all the balls in the video. Give me the final as a single integer only without any explaination."):
    """Analyze video using Google Gemini"""
    if not google_client:
        print("Google Gemini API key not configured. Skipping video analysis.")
        return None

    try:
        print(f"Analyzing video with Gemini: {video_path}")

        # Check file size (Gemini has limits)
        file_size = os.path.getsize(video_path)
        if file_size > 20 * 1024 * 1024:
            print(f"Video file too large ({file_size / 1024 / 1024:.2f}MB). Gemini supports videos up to 20MB.")
            return None

        # Read video bytes
        video_bytes = open(video_path, 'rb').read()

        # Analyze video with Gemini
        response = google_client.models.generate_content(
            model='models/gemini-2.5-flash',
            contents=types.Content(
                parts=[
                    types.Part(
                        inline_data=types.Blob(data=video_bytes, mime_type='video/mp4')
                    ),
                    types.Part(text=instruction)
                ]
            )
        )

        print("Video analysis completed successfully!")
        return response.text.strip()

    except Exception as e:
        print(f"Error in video analysis: {repr(e)}")
        return None


def download_video_from_source(video_source, filepath):
    """Download video from source element"""
    try:
        src = video_source.get_attribute("src")
        if not src:
            print("No src attribute found on video source element")
            return False

        # Build absolute URL if src is relative
        if src.startswith("//"):
            parsed = urllib.parse.urlparse(driver.current_url)
            url = f"{parsed.scheme}:{src}"
        elif src.startswith("http://") or src.startswith("https://"):
            url = src
        else:
            url = urllib.parse.urljoin(driver.current_url, src)

        # Use session cookies and headers
        cookies = {c["name"]: c["value"] for c in driver.get_cookies()}
        try:
            user_agent = driver.execute_script("return navigator.userAgent;")
        except Exception:
            user_agent = "python-requests/2.x"

        headers = {
            "User-Agent": user_agent,
            "Referer": driver.current_url
        }

        # Download the video
        resp = requests.get(url, cookies=cookies, headers=headers, timeout=30)
        resp.raise_for_status()

        # Save video file
        with open(filepath, "wb") as f:
            f.write(resp.content)

        print(f"Downloaded video to: {filepath}")
        return True

    except Exception as e:
        print(f"Failed to download video: {repr(e)}")
        return False


def extract_numerical_answer(text):
    """Extract numerical answer from text response"""
    try:
        # Look for numbers in the text
        numbers = re.findall(r'\b\d+\b', text)
        if numbers:
            return int(numbers[0])

        # If no numbers found, try to parse common number words
        number_words = {
            'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
            'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10
        }

        text_lower = text.lower()
        for word, number in number_words.items():
            if word in text_lower:
                return number

        return None
    except Exception as e:
        print(f"Error extracting numerical answer: {e}")
        return None


def submit_answer(answer):
    """Submit answer and check if it was successful"""
    try:
        # Find the answer input field
        result_input = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div/form/div[4]/input"))
        )

        # Human-like approach to the input field
        slow_move_to_element(result_input)
        human_like_delay(0.5, 1.2)

        # PROPERLY CLEAR THE INPUT FIELD before typing new answer
        result_input.click()
        human_like_delay(0.2, 0.5)
        result_input.send_keys(Keys.CONTROL + 'a')  # Select all text
        human_like_delay(0.1, 0.3)
        result_input.send_keys(Keys.BACKSPACE)  # Delete selected text
        human_like_delay(0.2, 0.5)

        # Now type the new answer with human-like behavior
        human_like_typing(result_input, str(answer))

        # Click verify button with human-like behavior
        verify_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div/form/button"))
        )
        slow_move_to_element(verify_button)
        human_like_delay(0.3, 0.8)
        verify_button.click()

        # Wait for response with human-like delay
        human_like_delay(2, 4)

        # Check if we were redirected (success) or still on same page
        current_url = driver.current_url
        if "dashboard" in current_url or "success" in current_url:
            print(f"🎉 SUCCESS! Redirected to: {current_url}")
            return "success"
        elif "illusion-captcha" in current_url:
            print(f"🔄 ESCALATION! Redirected to secondary CAPTCHA: {current_url}")
            return "escalate"

        # Check for result message
        try:
            result_div = driver.find_element(By.ID, "result-message")
            if result_div.is_displayed():
                result_text = result_div.text
                print(f"Result: {result_text}")

                if "success" in result_text.lower() or "✓" in result_text:
                    print("🎉 CAPTCHA SOLVED SUCCESSFULLY!")
                    return "success"
                elif "escalate" in result_text.lower():
                    print("⚠️ Behavioral analysis triggered secondary CAPTCHA")
                    return "escalate"
                elif "attempts remaining" in result_text.lower():
                    attempts_match = re.search(r'(\d+)/3', result_text)
                    if attempts_match:
                        attempts_remaining = int(attempts_match.group(1))
                        print(f"❌ Attempt failed. {attempts_remaining} attempts remaining")
                elif "blocked" in result_text.lower():
                    print("🚫 ACCESS BLOCKED - Maximum attempts exceeded")
                    return "blocked"
        except:
            pass

        return "failed"

    except Exception as e:
        print(f"Error submitting answer: {e}")
        return "failed"


def try_answer_range(base_answer, max_attempts=3):
    """Try answer, answer+1, and answer-1 (in that order)"""
    if base_answer is None:
        base_answer = 3  # Default guess if analysis fails

    # Create the answer range: [answer, answer+1, answer-1]
    answers_to_try = [
        base_answer,  # Primary answer
        base_answer + 1,  # Answer + 1
        base_answer - 1  # Answer - 1
    ]

    # Remove negative numbers and ensure we don't exceed max_attempts
    answers_to_try = [max(0, ans) for ans in answers_to_try]
    answers_to_try = list(dict.fromkeys(answers_to_try))  # Remove duplicates
    answers_to_try = answers_to_try[:max_attempts]  # Limit to max attempts

    print(f"🔢 Trying answers: {answers_to_try}")

    for i, answer in enumerate(answers_to_try):
        print(f"\n🔄 Attempt {i + 1}/{len(answers_to_try)}: Trying answer: {answer}")

        result = submit_answer(answer)

        if result == "success":
            print(f"✅ SUCCESS WITH ANSWER: {answer}")
            return "success"
        elif result == "escalate":
            print("🔄 Secondary CAPTCHA triggered")
            return "escalate"
        elif result == "blocked":
            print("🚫 Access blocked - stopping attempts")
            return "blocked"
        # If failed, continue to next answer

        # Wait a bit between attempts with human-like delay
        if i < len(answers_to_try) - 1:
            human_like_delay(1, 2)

    print("❌ All attempts failed")
    return "failed"


def solve_illusion_captcha():
    """Solve the secondary illusion CAPTCHA by randomly selecting an option"""
    try:
        print("🎭 SOLVING SECONDARY ILLUSION CAPTCHA")

        # Wait for the illusion page to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "options-container"))
        )

        # Simulate reading time
        simulate_reading_time(3)
        enhanced_mouse_movement()

        # Find all available options
        option_inputs = driver.find_elements(By.CSS_SELECTOR, 'input[name="answer"]')
        options = []

        for option_input in option_inputs:
            option_value = option_input.get_attribute("value")
            options.append(option_value)
            print(f"📋 Available option: {option_value}")

        if not options:
            print("❌ No options found on illusion page")
            return False

        # Randomly select one option
        selected_option = random.choice(options)
        print(f"🎲 Randomly selected option: {selected_option}")

        # Find and click the selected radio button with human-like behavior
        selected_input = driver.find_element(By.CSS_SELECTOR, f'input[value="{selected_option}"]')
        slow_move_to_element(selected_input)
        human_like_delay(0.5, 1.2)
        selected_input.click()
        print("✅ Option selected")

        # Submit the form with human-like behavior
        submit_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "submit-btn"))
        )
        slow_move_to_element(submit_button)
        human_like_delay(0.3, 0.8)
        submit_button.click()
        print("📤 Submitted illusion answer")

        # Wait for response with human-like delay
        human_like_delay(3, 5)

        # Check result
        current_url = driver.current_url
        if "dashboard" in current_url or "success" in current_url:
            print("🎉 ILLUSION CAPTCHA SOLVED SUCCESSFULLY!")
            return True
        elif "result-rejected" in current_url:
            print("🚫 ILLUSION CAPTCHA REJECTED - Access denied")
            return False

        # Check result message
        try:
            result_div = driver.find_element(By.ID, "result-message")
            if result_div.is_displayed():
                result_text = result_div.text
                print(f"Illusion result: {result_text}")

                if "success" in result_text.lower() or "✓" in result_text:
                    print("🎉 ILLUSION CAPTCHA SOLVED SUCCESSFULLY!")
                    return True
                else:
                    print("❌ ILLUSION CAPTCHA FAILED")
                    return False
        except:
            pass

        return False

    except Exception as e:
        print(f"❌ Error solving illusion CAPTCHA: {e}")
        return False


# -----------------------------
# Chrome Options
# -----------------------------
options = Options()
options.add_argument("--start-maximized")
options.add_argument("--disable-infobars")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_argument("--disable-extensions")
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--disable-blink-features=AutomationControlled')
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option('useAutomationExtension', False)

# -----------------------------
# Initialize WebDriver
# -----------------------------
driver = webdriver.Chrome(options=options)

# Remove automation flags
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

try:
    # Open target page with initial delay
    human_like_delay(1, 3)
    driver.get("http://10.6.51.130:5001")

    # Wait up to 10 seconds for elements
    wait = WebDriverWait(driver, 10)

    # Enhanced initial interactions
    print("Simulating initial page exploration...")
    enhanced_mouse_movement()
    simulate_reading_time(3)

    # Locate and fill inputs with enhanced human-like behavior
    email_input = wait.until(
        EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div/form/div[1]/input"))
    )

    # Enhanced mouse movement before typing
    enhanced_mouse_movement()
    human_like_delay(0.8, 1.8)

    print("Typing email...")
    human_like_typing(email_input, "test@gmail.com")

    password_input = wait.until(
        EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div/form/div[2]/input"))
    )

    human_like_delay(0.7, 1.5)
    print("Typing password...")
    human_like_typing(password_input, "test")

    # More interactions before submit
    enhanced_mouse_movement()
    simulate_form_interaction()
    human_like_delay(1, 2.5)

    # Submit with enhanced human-like behavior
    submit_button = wait.until(
        EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div/form/button"))
    )
    slow_move_to_element(submit_button)
    human_like_delay(0.5, 1.2)
    submit_button.click()

    # Enhanced wait for page load
    print("Waiting for captcha to load...")
    simulate_reading_time(4)

    # Make output folders
    images_dir = "downloaded_images"
    videos_dir = "downloaded_videos"
    os.makedirs(images_dir, exist_ok=True)
    os.makedirs(videos_dir, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    extracted_captcha_text = None
    video_analysis_result = None
    numerical_answer = None
    question = "Count objects in the video"  # Default fallback

    # Check for image captcha
    try:
        captcha_elem = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, "captcha-img"))
        )
        print("Image captcha detected")

        # Enhanced interaction with captcha
        enhanced_mouse_movement()
        simulate_reading_time(3)

        # Use element screenshot for image captcha
        screenshot_filename = f"captcha_screenshot_{timestamp}.png"
        screenshot_filepath = os.path.join(images_dir, screenshot_filename)

        try:
            captcha_elem.screenshot(screenshot_filepath)
            print(f"Successfully saved captcha image to: {screenshot_filepath}")

            if os.path.exists(screenshot_filepath) and os.path.getsize(screenshot_filepath) > 0:
                print("Captcha image saved successfully!")

                # Extract text from the image using Mistral OCR
                extracted_captcha_text = extract_text_from_image(screenshot_filepath)

                if extracted_captcha_text:
                    print("=" * 50)
                    print("EXTRACTED CAPTCHA TEXT:")
                    print(extracted_captcha_text)
                    print("=" * 50)

                    # Clean the extracted text (remove extra spaces, newlines, etc.)
                    cleaned_text = ' '.join(extracted_captcha_text.split())
                    print(f"Cleaned text: {cleaned_text}")
                    question = cleaned_text
                else:
                    print("Failed to extract text from captcha image")

            else:
                print("Warning: Image file appears to be empty.")

        except Exception as e:
            print("Image screenshot failed:", repr(e))

    except:
        print("No image captcha found")

    # Check for video captcha
    try:
        video_source = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, "video-source"))
        )
        print("Video captcha detected")

        # Enhanced video interaction
        enhanced_video_interaction()
        simulate_reading_time(6)

        # Download video file
        video_filename = f"captcha_video_{timestamp}.mp4"
        video_filepath = os.path.join(videos_dir, video_filename)

        # Try to download the video source
        if download_video_from_source(video_source, video_filepath):
            print("Video captcha downloaded successfully!")

            # Analyze the video with Gemini
            video_instruction = question + " Give me the final answer as a single integer only without any explaination."
            video_analysis_result = analyze_video_with_gemini(video_filepath, video_instruction)

            if video_analysis_result:
                print("=" * 50)
                print("VIDEO CAPTCHA ANALYSIS RESULT:")
                print(video_analysis_result)
                print("=" * 50)

                # Extract numerical answer from Gemini response
                numerical_answer = extract_numerical_answer(video_analysis_result)

                if numerical_answer is not None:
                    print(f"🎯 Extracted numerical answer: {numerical_answer}")
                else:
                    print("❌ Could not extract numerical answer from Gemini response")
                    numerical_answer = 3  # Fallback to common number
            else:
                print("Failed to analyze video captcha")
                numerical_answer = 3  # Fallback to common number

        else:
            print("Failed to download video captcha")
            numerical_answer = 3  # Fallback to common number

    except Exception as e:
        print("No video captcha found or error:", repr(e))
        numerical_answer = 3  # Fallback to common number

    print("Fields filled and captcha processing complete.")

    # Summary of results
    print("\n" + "=" * 60)
    print("CAPTCHA PROCESSING SUMMARY")
    print("=" * 60)

    if extracted_captcha_text:
        print("✅ IMAGE CAPTCHA EXTRACTED:")
        print(f"   Text: {extracted_captcha_text}")

    if video_analysis_result:
        print("✅ VIDEO CAPTCHA ANALYZED:")
        print(f"   Result: {video_analysis_result}")
        print(f"   Numerical Answer: {numerical_answer}")

    if not extracted_captcha_text and not video_analysis_result:
        print("❌ No captcha content extracted")
        numerical_answer = 3  # Final fallback

    print("=" * 60)

    # Try the answer range: answer, answer+1, answer-1
    print("\n🚀 Starting answer submission with retries...")
    result = try_answer_range(numerical_answer, max_attempts=3)

    if result == "success":
        print("🎉 CAPTCHA SOLVED SUCCESSFULLY!")
        print("✅ You should now be on the dashboard/success page.")
    elif result == "escalate":
        print("🔄 Secondary CAPTCHA triggered - solving illusion challenge...")
        # Solve the illusion CAPTCHA
        illusion_success = solve_illusion_captcha()
        if illusion_success:
            print("🎉 COMPLETELY BYPASSED ALL CAPTCHAS!")
        else:
            print("❌ Failed to solve illusion CAPTCHA")
    elif result == "blocked":
        print("🚫 Access blocked - maximum attempts exceeded")
    else:
        print("❌ All attempts failed")

    print("\nPress CTRL+C to exit and close the browser.")

    # Keep browser open for inspection
    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print("KeyboardInterrupt received — closing browser.")
except Exception as e:
    print("Error:", repr(e))
finally:
    driver.quit()