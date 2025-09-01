from __future__ import annotations
import os, secrets
from pathlib import Path
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

db = SQLAlchemy()
DATA_DIR = Path("/var/www/html/divingtemp")           # NEW
UPLOAD_DIR = DATA_DIR / "uploads"   
ALLOWED_EXT = {"json", "csv", "txt"}
MAX_CONTENT_LENGTH = 10 * 1024 * 1024

def create_app() -> Flask:
    load_dotenv(DATA_DIR / ".env")
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.update(
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{DATA_DIR / 'dive.db'}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        MAX_CONTENT_LENGTH=MAX_CONTENT_LENGTH,
        SECRET_KEY=os.getenv("SECRET_KEY", secrets.token_hex(16)),
        UPLOAD_DIR=str(UPLOAD_DIR),
        ALLOWED_EXT=list(ALLOWED_EXT),
        TEMPLATES_AUTO_RELOAD=True,
    )
    app.jinja_env.auto_reload = True
    UPLOAD_DIR.mkdir(exist_ok=True)
    db.init_app(app)
    with app.app_context():
        from models import DiveSite, DiveProfile  # noqa
        db.create_all()
    from routes import bp
    app.register_blueprint(bp)
    @app.get("/")
    def index():
        return render_template("index.html")
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
