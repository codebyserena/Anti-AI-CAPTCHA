import os
from flask import Blueprint, render_template, send_file, request, redirect, url_for, flash, session, Response, jsonify, \
    current_app
import io
from .instruction_generator import generate_noisy_text_captcha
from .behavioral_analyzer import analyze_behavior
from .illusion_generator import IllusionCaptcha, get_illusion_challenge

main = Blueprint('main', __name__)

# Initialize illusion generator
illusion_captcha = IllusionCaptcha()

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
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        session['email'] = email
    return render_template("verify.html")

@main.route("/captcha")
def captcha():
    question = "How many cars are shown in the video?"
    captcha_text, image_bytes = generate_noisy_text_captcha(text=question)
    return Response(image_bytes, mimetype="image/png")

@main.route("/validate-captcha", methods=["POST"])
def validate_captcha():
    """
    Enhanced validation combining video answer correctness with behavioral analysis
    Escalates to illusion CAPTCHA if suspicious behavior detected
    """
    try:
        data = request.get_json()
        
        # Extract answer and behavioral data
        user_answer = data.get("answer", "").strip()
        behavioral_data = data.get("behavioral", {})
        
        # Validate video answer
        correct_answer = "4"
        video_correct = str(user_answer) == str(correct_answer)
        
        # Analyze behavioral data
        behavioral_analysis = analyze_behavior(behavioral_data)
        human_confidence = behavioral_analysis['human_confidence']
        is_suspicious = behavioral_analysis['is_suspicious']
        
        # Combined scoring logic
        video_score = 100 if video_correct else 0
        final_score = (video_score * 0.6) + (human_confidence * 0.4) # change this for fine-tuning


        
        # ESCALATION LOGIC: If video correct but behavior suspicious, escalate
        if video_correct and human_confidence < 50: # change this for fine-tuning
            # Store data in session for illusion challenge
            session['escalated'] = True
            session['first_attempt'] = {
                    'human_confidence': float(human_confidence),
                    'video_correct': bool(video_correct),
                    'final_score': float(final_score)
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
            return jsonify({
                "status": "success",
                "message": "Verification successful! Access granted.",
                "redirect": "/dashboard",
                "details": {
                    "video_correct": video_correct,
                    "human_confidence": human_confidence,
                    "final_score": round(final_score, 1),
                    "behavioral_breakdown": behavioral_analysis['detailed_scores']
                }
            })

        # Wrong answer but human-like behavior - allow retry
        elif not video_correct and human_confidence >= 60:
            return jsonify({
                "status": "error",
                "message": "Incorrect answer. Please watch carefully and try again.",
                "details": {
                    "video_correct": video_correct,
                    "human_confidence": human_confidence,
                    "final_score": round(final_score, 1),
                    "allow_retry": True
                }
            })

        # Both failed
        else:
            return jsonify({
                "status": "error",
                "message": "Verification failed. Incorrect answer or suspicious behavior.",
                "details": {
                    "video_correct": video_correct,
                    "human_confidence": human_confidence,
                    "final_score": round(final_score, 1),
                    "suspicious_reasons": behavioral_analysis['suspicious_reasons']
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
    session['current_challenge'] = challenge['id']
    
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
            # If image doesn't exist, return placeholder
            # In production, you'd have all illusion images ready
            return f"Placeholder for {illusion_id}", 404
    
    except Exception as e:
        print(f"Error serving illusion image: {str(e)}")
        return "Error loading image", 500

@main.route("/validate-illusion", methods=["POST"])
def validate_illusion():
    """
    Validate answer to illusion CAPTCHA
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
            # Passed illusion CAPTCHA - clear escalation flag
            first_attempt = session.get('first_attempt', {})
            session.pop('escalated', None)
            session.pop('current_challenge', None)
            
            return jsonify({
                "status": "success",
                "message": "Verification successful! Access granted.",
                "redirect": "/dashboard",  # Or wherever you want to send them
                "details": {
                    "illusion_correct": True,
                    "challenge_type": challenge_id,
                    "escalation_passed": True,
                    "original_scores": first_attempt
                }
            })
        else:
            # Failed illusion CAPTCHA
            return jsonify({
                "status": "error",
                "message": "Incorrect answer. Please try again.",
                "details": {
                    "illusion_correct": False,
                    "correct_answer": correct_answer,
                    "hint": "Look carefully at the image. Optical illusions can be tricky!"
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
    video_path = os.path.join(current_app.root_path, "dataset", "cars.mp4")
    return send_file(video_path, mimetype="video/mp4")

@main.route("/dashboard")
def dashboard():
    """Placeholder dashboard page after successful verification"""
    return render_template("result.html", message="Access Granted! Welcome to the system.")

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