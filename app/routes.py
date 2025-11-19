import os
from flask import Blueprint, render_template, send_file, request, redirect, url_for, flash, session, Response, jsonify, \
    current_app
import io
from .instruction_generator import generate_noisy_text_captcha
from .behavioral_analyzer import analyze_behavior

main = Blueprint('main', __name__)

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

@main.route("/verify", methods=["POST"])
def verify():
    email = request.form.get("email")
    password = request.form.get("password")
    # Store credentials in session if needed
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
    """
    try:
        data = request.get_json()
        
        # Extract answer and behavioral data
        user_answer = data.get("answer", "").strip()
        behavioral_data = data.get("behavioral", {})
        
        # Validate video answer (currently hardcoded to "4")
        # TODO: Make this dynamic based on actual video content
        correct_answer = "4"
        video_correct = str(user_answer) == str(correct_answer)
        
        # Analyze behavioral data
        behavioral_analysis = analyze_behavior(behavioral_data)
        human_confidence = behavioral_analysis['human_confidence']
        is_suspicious = behavioral_analysis['is_suspicious']
        
        # Combined scoring logic
        # Video correctness contributes 60%, behavioral contributes 40%
        if video_correct:
            video_score = 100
        else:
            video_score = 0
        
        final_score = (video_score * 0.6) + (human_confidence * 0.4)
        
        # Decision logic based on combined score
        if final_score >= 70 and video_correct:
            # Both video answer correct and behavioral looks human
            return jsonify({
                "status": "success",
                "message": "Verification successful! Access granted.",
                "details": {
                    "video_correct": video_correct,
                    "human_confidence": human_confidence,
                    "final_score": round(final_score, 1),
                    "behavioral_breakdown": behavioral_analysis['detailed_scores']
                }
            })
        
        elif video_correct and human_confidence < 50:
            # Video answer correct but behavior is suspicious
            return jsonify({
                "status": "error",
                "message": "Suspicious behavior detected. Please try again.",
                "details": {
                    "video_correct": video_correct,
                    "human_confidence": human_confidence,
                    "final_score": round(final_score, 1),
                    "suspicious_reasons": behavioral_analysis['suspicious_reasons']
                }
            })
        
        elif not video_correct and human_confidence >= 60:
            # Video answer wrong but behavior seems human - allow retry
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
        
        else:
            # Both failed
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
        # Log the error for debugging
        print(f"Validation error: {str(e)}")
        return jsonify({
            "status": "error",
            "message": "Server error during validation. Please try again."
        }), 500

@main.route("/captcha-video")
def captcha_video():
    video_path = os.path.join(current_app.root_path, "dataset", "cars.mp4")
    return send_file(video_path, mimetype="video/mp4")

# Optional: Analytics endpoint to track behavioral patterns
@main.route("/log-behavioral", methods=["POST"])
def log_behavioral():
    """
    Optional endpoint to log behavioral data for research/tuning
    Useful for analyzing patterns and adjusting thresholds
    """
    try:
        data = request.get_json()
        session_id = data.get('sessionId')
        behavioral_analysis = analyze_behavior(data.get('behavioral', {}))
        
        # Here you could log to a file or database for analysis
        # For now, just return the analysis
        return jsonify({
            "status": "logged",
            "session_id": session_id,
            "analysis": behavioral_analysis
        })
    
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500