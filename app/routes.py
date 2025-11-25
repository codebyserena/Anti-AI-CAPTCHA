import os
import json
import random
from flask import Blueprint, render_template, send_file, request, redirect, url_for, flash, session, Response, jsonify, \
    current_app
import io
from .instruction_generator import generate_noisy_text_captcha
from .behavioral_analyzer import analyze_behavior
from .illusion_generator import IllusionCaptcha, get_illusion_challenge

main = Blueprint('main', __name__)

# Initialize illusion generator
illusion_captcha = IllusionCaptcha()


# Load video dataset
def load_video_dataset():
    """Load video dataset from JSON file"""
    dataset_path = os.path.join(current_app.root_path, "dataset", "videos", "videoDataset.json")
    try:
        with open(dataset_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Warning: videoDataset.json not found at {dataset_path}")
        # Return default dataset for cars.mp4
        return {
            "videos": [
                {
                    "filename": "cars.mp4",
                    "questions": [
                        {
                            "id": "cars_q1",
                            "question": "How many cars are shown in the video?",
                            "answer": "4",
                            "difficulty": "easy"
                        }
                    ]
                }
            ]
        }


def get_random_video_challenge():
    """Get a random video and question from the dataset"""
    dataset = load_video_dataset()

    # Select a random video
    video = random.choice(dataset['videos'])

    # Select a random question for that video
    question_data = random.choice(video['questions'])

    return {
        'video_filename': video['filename'],
        'question_id': question_data['id'],
        'question': question_data['question'],
        'answer': question_data['answer'],
        'difficulty': question_data.get('easy')
    }


# Login page
@main.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        captcha_input = request.form.get('captcha_input')
        correct_captcha = request.form.get('correct_captcha')
        if captcha_input == correct_captcha:
            return render_template('result.html', message=f'Login successful! Hello {username}')
        else:
            flash("Incorrect CAPTCHA. Try again.")
            return redirect(url_for('main.login'))
    return render_template('login.html')


@main.route('/captcha_image/<captcha_text>')
def captcha_image(captcha_text):
    img_bytes = io.BytesIO()
    generate_noisy_text_captcha(captcha_text, output_path=img_bytes)
    img_bytes.seek(0)
    return send_file(img_bytes, mimetype='image/png')


@main.route("/verify", methods=["GET", "POST"])
def verify():
    """Initialize verification session with random video challenge"""
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        session['email'] = email

    # Get random video challenge and store in session
    challenge = get_random_video_challenge()
    session['current_challenge'] = challenge

    # Initialize attempt counter
    session['captcha_attempts'] = 0

    return render_template("verify.html")


@main.route("/captcha")
def captcha():
    """Serve the captcha instruction image based on current challenge"""
    # Get current challenge from session
    challenge = session.get('current_challenge')

    if not challenge:
        # If no challenge in session, create one
        challenge = get_random_video_challenge()
        session['current_challenge'] = challenge
        session['captcha_attempts'] = 0

    question = challenge['question']
    captcha_text, image_bytes = generate_noisy_text_captcha(text=question)
    return Response(image_bytes, mimetype="image/png")


@main.route("/validate-captcha", methods=["POST"])
def validate_captcha():
    """
    Enhanced validation combining video answer correctness with behavioral analysis
    Escalates to illusion CAPTCHA if suspicious behavior detected
    LIMITED TO 3 ATTEMPTS - Redirects to rejection page after 3 failures
    """
    try:
        data = request.get_json()

        # Extract answer and behavioral data
        user_answer = data.get("answer", "").strip().lower()
        behavioral_data = data.get("behavioral", {})

        # Get correct answer from session
        challenge = session.get('current_challenge')
        if not challenge:
            return jsonify({
                "status": "error",
                "message": "Session expired. Please refresh the page."
            }), 400

        # Initialize attempts counter if not exists
        if 'captcha_attempts' not in session:
            session['captcha_attempts'] = 0

        correct_answer = challenge['answer'].lower()

        # Validate video answer (case-insensitive comparison)
        video_correct = str(user_answer) == str(correct_answer)

        # Analyze behavioral data
        behavioral_analysis = analyze_behavior(behavioral_data)
        human_confidence = behavioral_analysis['human_confidence']
        is_suspicious = behavioral_analysis['is_suspicious']

        # Combined scoring logic
        video_score = 100 if video_correct else 0
        final_score = (video_score * 0.6) + (human_confidence * 0.4)  # Adjust weights as needed

        # ESCALATION LOGIC: If video correct but behavior suspicious, escalate
        if video_correct and human_confidence < 50:  # Threshold for escalation
            # Store data in session for illusion challenge
            session['escalated'] = True
            session['first_attempt'] = {
                'human_confidence': float(human_confidence),
                'video_correct': bool(video_correct),
                'final_score': float(final_score),
                'challenge_id': challenge['question_id'],
                'attempts_used': session['captcha_attempts']
            }

            try:
                response = {
                    "status": "escalate",
                    "message": "Unusual activity detected. Additional verification required.",
                    "redirect": "/illusion-captcha",
                    "details": {
                        "video_correct": bool(video_correct),
                        "human_confidence": float(human_confidence),
                        "reason": "Suspicious behavioral patterns detected"
                    }
                }
                return jsonify(response)
            except Exception as e:
                print("JSON ERROR:", e)
                return jsonify({"error": str(e)}), 500

        # Normal pass
        if final_score >= 70 and video_correct:
            # Clear challenge and attempts from session
            session.pop('current_challenge', None)
            session.pop('captcha_attempts', None)

            return jsonify({
                "status": "success",
                "message": "Verification successful! Access granted.",
                "redirect": "/dashboard",
                "details": {
                    "video_correct": video_correct,
                    "human_confidence": human_confidence,
                    "final_score": round(final_score, 1),
                    "behavioral_breakdown": behavioral_analysis['detailed_scores'],
                    "attempts_used": session.get('captcha_attempts', 0) + 1
                }
            })

        # FAILED ATTEMPT - Increment counter
        session['captcha_attempts'] = session.get('captcha_attempts', 0) + 1
        attempts_remaining = 3 - session['captcha_attempts']

        # Check if max attempts reached
        if session['captcha_attempts'] >= 3:
            # Clear session data
            print("sample print")
            session.pop('current_challenge', None)
            session.pop('captcha_attempts', None)
            session.pop('escalated', None)
            print("sample print2")
            return jsonify({
                "status": "blocked",
                "message": "Maximum attempts exceeded. Access denied.",
                "redirect": "/result-rejected",
                "details": {
                    "video_correct": video_correct,
                    "human_confidence": human_confidence,
                    "final_score": round(final_score, 1),
                    "attempts_used": 3,
                    "reason": "Maximum verification attempts exceeded"
                }
            })

        # Wrong answer but human-like behavior - allow retry (if attempts remaining)
        if not video_correct and human_confidence >= 60:
            return jsonify({
                "status": "error",
                "message": f"Incorrect answer. {attempts_remaining} attempt{'s' if attempts_remaining != 1 else ''} remaining.",
                "details": {
                    "video_correct": video_correct,
                    "human_confidence": human_confidence,
                    "final_score": round(final_score, 1),
                    "allow_retry": True,
                    "attempts_remaining": attempts_remaining,
                    "attempts_used": session['captcha_attempts'],
                    "hint": f"Expected answer: {correct_answer}" if current_app.debug else None
                }
            })

        # Both failed
        else:
            return jsonify({
                "status": "error",
                "message": f"Verification failed. {attempts_remaining} attempt{'s' if attempts_remaining != 1 else ''} remaining.",
                "details": {
                    "video_correct": video_correct,
                    "human_confidence": human_confidence,
                    "final_score": round(final_score, 1),
                    "suspicious_reasons": behavioral_analysis['suspicious_reasons'],
                    "attempts_remaining": attempts_remaining,
                    "attempts_used": session['captcha_attempts']
                }
            })

    except Exception as e:
        print(f"Validation error: {str(e)}")
        return jsonify({
            "status": "error",
            "message": "Server error during validation. Please try again."
        }), 500


@main.route("/illusion-captcha", methods=["GET"])
def illusion_captcha_page():
    """
    Secondary CAPTCHA challenge for suspicious users
    Uses optical illusions that are hard for AI to solve
    """
    # Check if user was escalated
    if not session.get('escalated'):
        return redirect(url_for('main.verify'))

    # Get a random illusion challenge (medium difficulty for escalated users)
    challenge = get_illusion_challenge(difficulty='medium')

    # Store challenge in session for validation
    session['current_illusion_challenge'] = challenge['id']

    return render_template('illusion_captcha.html', challenge=challenge)


@main.route("/illusion-image/<illusion_id>")
def illusion_image(illusion_id):
    """Serve illusion images from dataset"""
    try:
        # Get the image filename from the illusion challenge
        challenge = illusion_captcha.get_challenge_by_id(illusion_id)
        if not challenge:
            return "Image not found", 404

        image_filename = challenge['image']
        image_path = os.path.join(current_app.root_path, "dataset", "illusions", image_filename)

        if os.path.exists(image_path):
            return send_file(image_path, mimetype='image/png')
        else:
            return f"Placeholder for {illusion_id}", 404

    except Exception as e:
        print(f"Error serving illusion image: {str(e)}")
        return "Error loading image", 500


@main.route("/validate-illusion", methods=["POST"])
def validate_illusion():
    """
    Validate answer to illusion CAPTCHA
    Failed attempts result in permanent rejection - NO RETRY
    """
    try:
        data = request.get_json()
        challenge_id = data.get("challenge_id")
        user_answer = data.get("answer")

        # Check if this user was actually escalated
        if not session.get('escalated'):
            return jsonify({
                "status": "error",
                "message": "Invalid session"
            }), 403

        # Validate the illusion answer
        is_correct, correct_answer = illusion_captcha.validate_answer(challenge_id, user_answer)

        if is_correct:
            # Passed illusion CAPTCHA - clear escalation flag and grant access
            first_attempt = session.get('first_attempt', {})
            session.pop('escalated', None)
            session.pop('current_illusion_challenge', None)
            session.pop('current_challenge', None)
            session.pop('captcha_attempts', None)

            return jsonify({
                "status": "success",
                "message": "Verification successful! Access granted.",
                "redirect": "/dashboard",
                "details": {
                    "illusion_correct": True,
                    "challenge_type": challenge_id,
                    "escalation_passed": True,
                    "original_scores": first_attempt
                }
            })
        else:
            # Failed illusion CAPTCHA - PERMANENT REJECTION, NO RETRY
            first_attempt = session.get('first_attempt', {})

            # Clear all session data
            session.pop('escalated', None)
            session.pop('current_illusion_challenge', None)
            session.pop('current_challenge', None)
            session.pop('first_attempt', None)
            session.pop('captcha_attempts', None)

            return jsonify({
                "status": "rejected",
                "message": "Verification failed. Access denied.",
                "redirect": "/result-rejected",
                "details": {
                    "illusion_correct": False,
                    "reason": "Failed secondary verification challenge",
                    "original_scores": first_attempt
                }
            })

    except Exception as e:
        print(f"Illusion validation error: {str(e)}")
        return jsonify({
            "status": "error",
            "message": "Server error during validation."
        }), 500


@main.route("/captcha-video")
def captcha_video():
    """Serve the video file based on current challenge"""
    # Get current challenge from session
    challenge = session.get('current_challenge')

    if not challenge:
        # Default to cars.mp4 if no challenge
        video_filename = "cars.mp4"
    else:
        video_filename = challenge['video_filename']

    video_path = os.path.join(current_app.root_path, "dataset", "videos", video_filename)

    if os.path.exists(video_path):
        return send_file(video_path, mimetype="video/mp4")
    else:
        return f"Video not found: {video_filename}", 404


@main.route("/dashboard")
def dashboard():
    """Dashboard page after successful verification"""
    return render_template("result.html", message="Access Granted! Welcome to the system.")


@main.route("/result-rejected")
def result_rejected():
    """Rejection page for failed verification attempts"""
    return render_template("result.html",
                           message="Access Denied",
                           status="rejected",
                           details="Verification failed. You have been identified as a potential bot or automated system. Maximum attempts exceeded.")


# Optional: Analytics endpoint
@main.route("/log-behavioral", methods=["POST"])
def log_behavioral():
    """Log behavioral data for research/tuning"""
    try:
        data = request.get_json()
        session_id = data.get('sessionId')
        behavioral_analysis = analyze_behavior(data.get('behavioral', {}))

        return jsonify({
            "status": "logged",
            "session_id": session_id,
            "analysis": behavioral_analysis
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


# Debug endpoint to view current challenge (remove in production)
@main.route("/debug/current-challenge")
def debug_challenge():
    """Debug endpoint to see current challenge"""
    if not current_app.debug:
        return "Not available in production", 403

    challenge = session.get('current_challenge', 'No challenge in session')
    attempts = session.get('captcha_attempts', 0)
    return jsonify({
        'challenge': challenge,
        'attempts_used': attempts,
        'attempts_remaining': 3 - attempts
    })

@main.route("/ping")
def ping():
    return {"message":"Hello"}