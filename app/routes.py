import os
import json
import random
import secrets
import time
import hashlib
from flask import Blueprint, render_template, send_file, request, redirect, url_for, flash, session, Response, jsonify, \
    current_app
import io
from .instruction_generator import generate_noisy_text_captcha
from .behavioral_analyzer import analyze_behavior
from .illusion_generator import IllusionCaptcha, get_illusion_challenge

main = Blueprint('main', __name__)

# Initialize illusion generator
illusion_captcha = IllusionCaptcha()

# Token storage with resource mapping
media_tokens = {}


def generate_media_token(resource_type, resource_data=None):
    """
    Generate a secure token that encodes the resource type
    Returns: (token, timestamp)
    """
    token = secrets.token_urlsafe(48)  # Long random token
    timestamp = time.time()

    # Store what this token maps to
    media_tokens[token] = {
        'type': resource_type,  # 'captcha_image' or 'captcha_video'
        'data': resource_data,  # Additional data if needed
        'timestamp': timestamp,
        'used': False  # Track if one-time token has been used
    }

    return token, timestamp


def validate_and_get_media(token):
    """Validate token and return resource info"""
    if token not in media_tokens:
        return None, "Invalid token"

    token_data = media_tokens[token]
    current_time = time.time()

    # Check expiration (60 seconds for most, 120 for video to allow replays)
    max_age = 120 if token_data['type'] == 'captcha_video' else 60
    if current_time - token_data['timestamp'] > max_age:
        del media_tokens[token]
        return None, "Token expired"

    # For one-time tokens (captcha image), mark as used
    if token_data['type'] == 'captcha_image':
        if token_data['used']:
            return None, "Token already used"
        token_data['used'] = True

    return token_data, None


def cleanup_expired_tokens():
    """Remove expired tokens"""
    current_time = time.time()
    expired = []
    for token, data in media_tokens.items():
        max_age = 120 if data['type'] == 'captcha_video' else 60
        if current_time - data['timestamp'] > max_age:
            expired.append(token)

    for token in expired:
        del media_tokens[token]


# Load video dataset
def load_video_dataset():
    """Load video dataset from JSON file"""
    dataset_path = os.path.join(current_app.root_path, "dataset", "videos", "videoDataset.json")
    try:
        with open(dataset_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Warning: videoDataset.json not found at {dataset_path}")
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
    video = random.choice(dataset['videos'])
    question_data = random.choice(video['questions'])

    return {
        'video_filename': video['filename'],
        'question_id': question_data['id'],
        'question': question_data['question'],
        'answer': question_data['answer'],
        'difficulty': question_data.get('easy')
    }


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

@main.route('/shop/')
def shop():
    
    return render_template('shop.html')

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
    session['captcha_attempts'] = 0

    # Generate tokens for media access with resource type encoded
    captcha_token, _ = generate_media_token('captcha_image')
    video_token, _ = generate_media_token('captcha_video')

    # Store tokens in session
    session['captcha_token'] = captcha_token
    session['video_token'] = video_token

    # Cleanup old tokens
    cleanup_expired_tokens()

    return render_template("verify.html")


@main.route("/m/<token>")
def serve_media(token):
    """
    Generic media endpoint - serves any media based on token
    Completely hides what type of resource is being served
    """
    # Validate token and get resource info
    token_data, error = validate_and_get_media(token)

    if error:
        return error, 403

    resource_type = token_data['type']

    # Serve captcha image
    if resource_type == 'captcha_image':
        challenge = session.get('current_challenge')
        if not challenge:
            return "Session expired", 403

        question = challenge['question']
        captcha_text, image_bytes = generate_noisy_text_captcha(text=question)
        return Response(image_bytes, mimetype="image/png")

    # Serve captcha video
    elif resource_type == 'captcha_video':
        challenge = session.get('current_challenge')
        if not challenge:
            return "Session expired", 403

        video_filename = challenge['video_filename']
        video_path = os.path.join(current_app.root_path, "dataset", "videos", video_filename)

        if not os.path.exists(video_path):
            return "Resource not found", 404

        return send_file(video_path, mimetype="video/mp4")

    # Serve illusion image
    elif resource_type == 'illusion_image':
        illusion_id = token_data.get('data')
        challenge = illusion_captcha.get_challenge_by_id(illusion_id)

        if not challenge:
            return "Image not found", 404

        image_filename = challenge['image']
        image_path = os.path.join(current_app.root_path, "dataset", "illusions", image_filename)

        if os.path.exists(image_path):
            return send_file(image_path, mimetype='image/png')
        else:
            return "Resource not found", 404

    else:
        return "Invalid resource type", 400


@main.route("/get-media-tokens", methods=["POST"])
def get_media_tokens():
    """Return media tokens from session"""
    if 'captcha_token' not in session or 'video_token' not in session:
        return jsonify({"error": "No active session"}), 403

    return jsonify({
        "captcha_token": session.get('captcha_token'),
        "video_token": session.get('video_token')
    })


@main.route("/refresh-media-token", methods=["POST"])
def refresh_media_token():
    """Generate new token for media refresh (replay button)"""
    if 'current_challenge' not in session:
        return jsonify({"error": "No active session"}), 403

    # Generate new video token
    video_token, _ = generate_media_token('captcha_video')
    session['video_token'] = video_token

    return jsonify({
        "video_token": video_token
    })


@main.route("/validate-captcha", methods=["POST"])
def validate_captcha():
    """
    Enhanced validation combining video answer correctness with behavioral analysis
    LIMITED TO 3 ATTEMPTS
    """
    try:
        data = request.get_json()
        user_answer = data.get("answer", "").strip().lower()
        behavioral_data = data.get("behavioral", {})

        challenge = session.get('current_challenge')
        if not challenge:
            return jsonify({
                "status": "error",
                "message": "Session expired. Please refresh the page."
            }), 400

        if 'captcha_attempts' not in session:
            session['captcha_attempts'] = 0

        correct_answer = challenge['answer'].lower()
        video_correct = str(user_answer) == str(correct_answer)

        behavioral_analysis = analyze_behavior(behavioral_data)
        human_confidence = behavioral_analysis['human_confidence']

        video_score = 100 if video_correct else 0
        final_score = (video_score * 0.6) + (human_confidence * 0.4)

        # ESCALATION LOGIC
        if video_correct and human_confidence < 50:
            session['escalated'] = True
            session['first_attempt'] = {
                'human_confidence': float(human_confidence),
                'video_correct': bool(video_correct),
                'final_score': float(final_score),
                'challenge_id': challenge['question_id'],
                'attempts_used': session['captcha_attempts']
            }

            return jsonify({
                "status": "escalate",
                "message": "Unusual activity detected. Additional verification required.",
                "redirect": "/illusion-captcha",
                "details": {
                    "video_correct": bool(video_correct),
                    "human_confidence": float(human_confidence),
                    "reason": "Suspicious behavioral patterns detected"
                }
            })

        # Normal pass
        if final_score >= 70 and video_correct:
            session.pop('current_challenge', None)
            session.pop('captcha_attempts', None)
            session.pop('captcha_token', None)
            session.pop('video_token', None)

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

        # FAILED ATTEMPT
        session['captcha_attempts'] = session.get('captcha_attempts', 0) + 1
        attempts_remaining = 3 - session['captcha_attempts']

        # Max attempts reached
        if session['captcha_attempts'] >= 3:
            session.pop('current_challenge', None)
            session.pop('captcha_attempts', None)
            session.pop('escalated', None)
            session.pop('captcha_token', None)
            session.pop('video_token', None)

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

        # Allow retry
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
                    "attempts_used": session['captcha_attempts']
                }
            })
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
    """Secondary CAPTCHA challenge for suspicious users"""
    if not session.get('escalated'):
        return redirect(url_for('main.verify'))

    challenge = get_illusion_challenge(difficulty='medium')
    session['current_illusion_challenge'] = challenge['id']

    # Generate token for illusion image
    illusion_token, _ = generate_media_token('illusion_image', challenge['id'])
    session['illusion_token'] = illusion_token

    return render_template('illusion_captcha.html', challenge=challenge, illusion_token=illusion_token)


@main.route("/validate-illusion", methods=["POST"])
def validate_illusion():
    """Validate answer to illusion CAPTCHA"""
    try:
        data = request.get_json()
        challenge_id = data.get("challenge_id")
        user_answer = data.get("answer")

        if not session.get('escalated'):
            return jsonify({
                "status": "error",
                "message": "Invalid session"
            }), 403

        is_correct, correct_answer = illusion_captcha.validate_answer(challenge_id, user_answer)

        if is_correct:
            first_attempt = session.get('first_attempt', {})
            session.pop('escalated', None)
            session.pop('current_illusion_challenge', None)
            session.pop('current_challenge', None)
            session.pop('captcha_attempts', None)
            session.pop('illusion_token', None)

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
            first_attempt = session.get('first_attempt', {})
            session.pop('escalated', None)
            session.pop('current_illusion_challenge', None)
            session.pop('current_challenge', None)
            session.pop('first_attempt', None)
            session.pop('captcha_attempts', None)
            session.pop('illusion_token', None)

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
                           details="Verification failed. Maximum attempts exceeded.")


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
        'attempts_remaining': 3 - attempts,
        'tokens': {
            'captcha': session.get('captcha_token', 'none'),
            'video': session.get('video_token', 'none')
        }
    })

@main.route("/ping")
def ping():
    return {"message":"Hello"}