from flask import Flask
from config import Config
from extensions import db, bcrypt, jwt
from routes import bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.secret_key = "super-secret-key"  # ⚠️ Change this in production!

    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)

    app.register_blueprint(bp)

    with app.app_context():
        db.create_all()

    return app

if __name__ == "__main__":
    create_app().run(debug=True)
