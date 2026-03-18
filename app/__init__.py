from flask import Flask

def create_app():
    app = Flask(__name__)
    app.secret_key = 'your-secret-key-here-change-this-in-production'
    from .routes import main
    app.register_blueprint(main)

    return app