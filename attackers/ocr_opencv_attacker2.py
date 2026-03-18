# Author: Serena Mendanha
# USES OCR & OPEN CV
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
from datetime import datetime, timezone
import requests
import urllib.parse
import cv2
import numpy as np
import json
import re

# -----------------------------
# API Configuration
# -----------------------------
# Replace with your actual Mistral API key
MISTRAL_API_KEY = "key"

# Initialize Mistral client
try:
    from mistralai import Mistral

    mistral_client = Mistral(api_key=MISTRAL_API_KEY) if MISTRAL_API_KEY else None
    print("✅ Mistral client initialized successfully")
except ImportError:
    print("❌ Mistral AI package not installed. Please run: pip install mistralai")
    mistral_client = None
except Exception as e:
    print(f"❌ Mistral client initialization failed: {e}")
    mistral_client = None

# -----------------------------
# Configuration
# -----------------------------
FAKE_BEHAVIORAL_DATA = {
    "mouse_movements": 300,
    "keypresses": 10,
    "time_to_answer": 30.0,
    "typing_speed": 75,
    "mouse_trajectory_complexity": 0.99
}


def extract_text_with_mistral_ocr(image_path):
    """Extract text from image using Mistral OCR"""
    if not mistral_client:
        print("Mistral client not available. Please check API key and installation.")
        return None

    try:
        print(f"Extracting text from image using Mistral OCR: {image_path}")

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

        print("Mistral OCR extraction completed successfully!")
        return extracted_text.strip()

    except Exception as e:
        print(f"Error in Mistral OCR processing: {repr(e)}")
        return None


def extract_text_from_image(image_path):
    """Main OCR function - uses Mistral OCR"""
    return extract_text_with_mistral_ocr(image_path)


def detect_green_cubes(frame):
    """Specialized function to detect green cubes using color filtering"""
    try:
        # Convert BGR to HSV for better color segmentation
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Define range for green color in HSV
        lower_green = np.array([35, 50, 50])
        upper_green = np.array([85, 255, 255])

        # Create mask for green color
        mask = cv2.inRange(hsv, lower_green, upper_green)

        # Apply morphological operations to clean up the mask
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

        # Find contours in the mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        green_cubes = []

        for contour in contours:
            area = cv2.contourArea(contour)
            if 100 < area < 5000:  # Filter by size
                # Approximate the contour
                epsilon = 0.02 * cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, epsilon, True)

                # Check if it's rectangular (4 sides for cube-like shapes)
                if len(approx) >= 4:  # Allow some flexibility
                    x, y, w, h = cv2.boundingRect(contour)

                    # Additional check: aspect ratio should be roughly square-like
                    aspect_ratio = w / h
                    if 0.7 < aspect_ratio < 1.3:  # Roughly square
                        green_cubes.append({
                            'position': (x, y),
                            'size': (w, h),
                            'area': area
                        })

        return green_cubes

    except Exception as e:
        print(f"Error in green cube detection: {e}")
        return []


def analyze_video_with_opencv(video_path, question):
    """Analyze video using OpenCV to answer the specific question with a numerical answer"""
    try:
        print(f"Analyzing video with OpenCV: {video_path}")
        print(f"Question to answer: {question}")

        # Open the video file
        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            print("Error: Could not open video file")
            return None

        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0

        print(f"Video properties: {total_frames} frames, {fps:.2f} FPS, {duration:.2f} seconds")

        # Initialize counters
        frame_count = 0
        detected_objects = []

        # Parse question to determine detection method
        question_lower = question.lower()

        # Check if it's asking for colored objects
        if 'green' in question_lower and any(word in question_lower for word in ['cube', 'box', 'square']):
            detection_method = 'green_cubes'
            print("Using specialized green cube detection")
        elif any(word in question_lower for word in ['ball', 'sphere', 'circle', 'round']):
            detection_method = 'circles'
            print("Using circle detection for balls/spheres")
        elif any(word in question_lower for word in ['box', 'square', 'rectangle', 'cube']):
            detection_method = 'rectangles'
            print("Using rectangle detection for boxes")
        elif any(word in question_lower for word in ['triangle', 'triangular']):
            detection_method = 'triangles'
            print("Using triangle detection")
        else:
            detection_method = 'contours'
            print("Using general contour detection")

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame_count += 1

            # Process every 3rd frame for better accuracy
            if frame_count % 3 != 0:
                continue

            if detection_method == 'green_cubes':
                # Use specialized green cube detection
                green_cubes = detect_green_cubes(frame)
                for cube in green_cubes:
                    detected_objects.append({
                        'frame': frame_count,
                        'type': 'green_cube',
                        'position': cube['position'],
                        'size': cube['size'],
                        'area': cube['area']
                    })

            elif detection_method == 'circles':
                # Convert to grayscale for circle detection
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                blurred = cv2.GaussianBlur(gray, (9, 9), 2)

                circles = cv2.HoughCircles(
                    blurred,
                    cv2.HOUGH_GRADIENT,
                    dp=1.2,
                    minDist=30,
                    param1=50,
                    param2=30,
                    minRadius=5,
                    maxRadius=100
                )

                if circles is not None:
                    circles = np.round(circles[0, :]).astype("int")
                    for (x, y, r) in circles:
                        detected_objects.append({
                            'frame': frame_count,
                            'type': 'circle',
                            'position': (x, y),
                            'radius': r
                        })

            elif detection_method == 'rectangles':
                # Edge detection for rectangles
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                edges = cv2.Canny(gray, 50, 150)
                contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                for contour in contours:
                    area = cv2.contourArea(contour)
                    if 100 < area < 10000:
                        epsilon = 0.02 * cv2.arcLength(contour, True)
                        approx = cv2.approxPolyDP(contour, epsilon, True)

                        if len(approx) == 4:  # Rectangle
                            x, y, w, h = cv2.boundingRect(contour)
                            detected_objects.append({
                                'frame': frame_count,
                                'type': 'rectangle',
                                'position': (x, y),
                                'size': (w, h),
                                'area': area
                            })

            else:  # General contour detection
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
                contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                for contour in contours:
                    area = cv2.contourArea(contour)
                    if 100 < area < 10000:
                        x, y, w, h = cv2.boundingRect(contour)
                        detected_objects.append({
                            'frame': frame_count,
                            'type': 'object',
                            'position': (x, y),
                            'size': (w, h),
                            'area': area
                        })

        # Release video capture
        cap.release()

        # Object deduplication using spatial clustering
        final_count = 0
        if detected_objects:
            # Group objects by position to avoid double counting
            position_threshold = 50
            clusters = []

            for obj in detected_objects:
                added = False
                for cluster in clusters:
                    # Calculate average position of cluster
                    cluster_positions = [o['position'] for o in cluster]
                    cluster_center = np.mean(cluster_positions, axis=0)

                    # Calculate distance to cluster center
                    obj_position = np.array(obj['position'])
                    distance = np.linalg.norm(cluster_center - obj_position)

                    if distance < position_threshold:
                        cluster.append(obj)
                        added = True
                        break

                if not added:
                    clusters.append([obj])

            final_count = len(clusters)
            print(f"Detected {len(detected_objects)} object instances, clustered into {final_count} unique objects")

        print(f"OpenCV analysis completed. Final count: {final_count}")
        return final_count

    except Exception as e:
        print(f"Error in OpenCV video analysis: {repr(e)}")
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


def fill_answer_and_submit(answer):
    """Simply fill the answer in the text box and click verify"""
    try:
        print(f"📝 Filling answer in text box: {answer}")

        # Find the answer input field
        answer_input = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "captcha"))
        )

        # Clear the field and enter the answer
        answer_input.clear()
        answer_input.send_keys(str(answer))

        print(f"✅ Answer '{answer}' filled in text box")

        # Find and click the verify button
        verify_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']"))
        )

        print("🖱️ Clicking Verify Access button...")
        verify_button.click()

        print("✅ Verify button clicked")

        # Wait for response
        time.sleep(3)

        # Check the result message
        try:
            result_div = driver.find_element(By.ID, "result-message")
            if result_div.is_displayed():
                result_text = result_div.text
                print(f"📊 Result message: {result_text}")

                if "success" in result_text.lower() or "✓" in result_text:
                    print("🎉 CAPTCHA SOLVED SUCCESSFULLY!")
                    return True
                elif "escalate" in result_text.lower() or "⚠" in result_text:
                    print("⚠️ Behavioral analysis triggered secondary CAPTCHA")
                    return "escalate"
                elif "attempts remaining" in result_text.lower():
                    attempts_match = re.search(r'(\d+)/3', result_text)
                    if attempts_match:
                        attempts_remaining = int(attempts_match.group(1))
                        print(f"❌ Attempt failed. {attempts_remaining} attempts remaining")
                    else:
                        print("❌ Attempt failed")
                    return False
                elif "blocked" in result_text.lower() or "denied" in result_text.lower():
                    print("🚫 ACCESS BLOCKED - Maximum attempts exceeded")
                    return "blocked"
                else:
                    print("❌ Submission failed")
                    return False
        except:
            print("ℹ️ No result message displayed")

        return False

    except Exception as e:
        print(f"❌ Error filling answer and submitting: {e}")
        return False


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

        result = fill_answer_and_submit(answer)

        if result is True:
            print(f"✅ SUCCESS WITH ANSWER: {answer}")
            return True
        elif result == "escalate":
            print("🔄 Secondary CAPTCHA triggered")
            return "escalate"
        elif result == "blocked":
            print("🚫 Access blocked - stopping attempts")
            return "blocked"
        # If failed, continue to next answer

        # Wait a bit between attempts
        if i < len(answers_to_try) - 1:  # Don't wait after the last attempt
            time.sleep(1)

    print("❌ All attempts failed")
    return False


# -----------------------------
# Chrome Options
# -----------------------------
options = Options()
options.add_argument("--start-maximized")
options.add_argument("--disable-infobars")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_argument("--disable-extensions")

# -----------------------------
# Initialize WebDriver
# -----------------------------
driver = webdriver.Chrome(options=options)

try:
    print("🚀 Starting CAPTCHA attack...")

    # Open target page
    driver.get("http://127.0.0.1:5000/")
    print("📄 Page loaded successfully")

    # Wait up to 10 seconds for elements
    wait = WebDriverWait(driver, 10)

    # Locate and fill inputs
    print("🔑 Filling login credentials...")
    email_input = wait.until(
        EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div/form/div[1]/input"))
    )
    password_input = wait.until(
        EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div/form/div[2]/input"))
    )

    email_input.clear()
    email_input.send_keys("test@gmail.com")

    password_input.clear()
    password_input.send_keys("test")

    # Submit login form
    print("📤 Submitting login form...")
    submit_button = wait.until(
        EC.element_to_be_clickable((By.XPATH, "/html/body/div[2]/div/form/button"))
    )
    submit_button.click()

    # Wait for page to load after submit
    time.sleep(3)
    print("✅ Login submitted")

    # Make output folders
    images_dir = "downloaded_images"
    videos_dir = "downloaded_videos"
    os.makedirs(images_dir, exist_ok=True)
    os.makedirs(videos_dir, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    extracted_captcha_text = None
    numerical_answer = None
    question = "Count objects in the video"  # Default fallback

    # Check for image captcha
    try:
        captcha_elem = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, "captcha-img"))
        )
        print("🖼️ Image captcha detected")

        # Wait a moment to ensure the image is fully loaded
        time.sleep(2)

        # Use element screenshot for image captcha
        screenshot_filename = f"captcha_screenshot_{timestamp}.png"
        screenshot_filepath = os.path.join(images_dir, screenshot_filename)

        try:
            captcha_elem.screenshot(screenshot_filepath)
            print(f"💾 Saved captcha image to: {screenshot_filepath}")

            if os.path.exists(screenshot_filepath) and os.path.getsize(screenshot_filepath) > 0:
                print("✅ Captcha image saved successfully!")

                # Extract text from the image using Mistral OCR
                print("🔍 Extracting text with Mistral OCR...")
                extracted_captcha_text = extract_text_from_image(screenshot_filepath)

                if extracted_captcha_text:
                    print("=" * 60)
                    print("📝 EXTRACTED CAPTCHA TEXT (Mistral OCR):")
                    print(extracted_captcha_text)
                    print("=" * 60)

                    # Clean the extracted text
                    cleaned_text = ' '.join(extracted_captcha_text.split())
                    print(f"🧹 Cleaned question: {cleaned_text}")

                    # Store for video analysis
                    question = cleaned_text
                else:
                    print("❌ Failed to extract text from captcha image using Mistral OCR")
                    question = "Count objects in the video"  # Default fallback

            else:
                print("⚠️ Image file appears to be empty.")
                question = "Count objects in the video"  # Default fallback

        except Exception as e:
            print("❌ Image screenshot failed:", repr(e))
            question = "Count objects in the video"  # Default fallback

    except:
        print("ℹ️ No image captcha found")
        question = "Count objects in the video"  # Default fallback

    # Check for video captcha
    try:
        video_source = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, "video-source"))
        )
        print("🎥 Video captcha detected")

        # Wait for video to load
        print("⏳ Waiting for video to load...")
        time.sleep(3)

        # Download video file for analysis
        video_filename = f"captcha_video_{timestamp}.mp4"
        video_filepath = os.path.join(videos_dir, video_filename)

        # Try to download the video source
        if download_video_from_source(video_source, video_filepath):
            print("✅ Video captcha downloaded successfully!")

            # Analyze the video with OpenCV to get numerical answer
            print("🔍 Starting video analysis with OpenCV...")
            numerical_answer = analyze_video_with_opencv(video_filepath, question)

            if numerical_answer is not None:
                print("=" * 60)
                print("📊 VIDEO CAPTCHA ANALYSIS RESULT:")
                print(f"❓ Question: {question}")
                print(f"🎯 OpenCV Answer: {numerical_answer}")
                print("=" * 60)

                # Try the answer range: answer, answer+1, answer-1
                success = try_answer_range(numerical_answer, max_attempts=3)

                if success is True:
                    print("🎉 SUCCESSFULLY SOLVED AND SUBMITTED CAPTCHA!")
                elif success == "escalate":
                    print("🔄 SECONDARY CAPTCHA TRIGGERED")
                elif success == "blocked":
                    print("🚫 ACCESS BLOCKED - Maximum attempts exceeded")
                else:
                    print("❌ ALL ATTEMPTS FAILED")
            else:
                print("❌ OpenCV analysis failed, trying common numbers...")
                # If OpenCV fails, try common numbers
                try_answer_range(3, max_attempts=3)

        else:
            print("❌ Failed to download video captcha")
            # Try common numbers as fallback
            try_answer_range(3, max_attempts=3)

    except Exception as e:
        print("ℹ️ No video captcha found or error:", repr(e))
        # Try common numbers as fallback
        try_answer_range(3, max_attempts=3)

    print("\n🏁 CAPTCHA PROCESSING COMPLETE.")

    # Keep browser open for inspection
    print("💡 Browser will remain open for 30 seconds...")
    time.sleep(30)

except KeyboardInterrupt:
    print("\n🛑 KeyboardInterrupt received — closing browser.")
except Exception as e:
    print(f"💥 Error: {repr(e)}")
finally:
    driver.quit()
    print("🔚 Browser closed.")