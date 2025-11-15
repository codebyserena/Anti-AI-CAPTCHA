import os

from flask import Blueprint, render_template, send_file, request, redirect, url_for, flash, session, Response, jsonify, \
    current_app
import io
from .instruction_generator import generate_noisy_text_captcha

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

    return render_template("verify.html")



@main.route("/captcha")
def captcha():
    question = "How many cars are shown in the video?"
    captcha_text, image_bytes = generate_noisy_text_captcha(text=question)
    return Response(image_bytes, mimetype="image/png")



@main.route("/validate-captcha", methods=["POST"])
def validate_captcha():
    user_answer = request.form.get("captcha", "").strip()
    if str(user_answer).strip() == "4":
        return jsonify({"status": "success", "message": "Captcha verified!"})
    else:
        return jsonify({"status": "error", "message": "Invalid captcha. Try again."})


@main.route("/captcha-video")
def captcha_video():
    video_path = os.path.join(current_app.root_path, "dataset", "cars.mp4")
    return send_file(video_path, mimetype="video/mp4")
