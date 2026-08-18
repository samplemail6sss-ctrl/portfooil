import os
import sqlite3
from flask import Flask
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from sqlalchemy.engine import make_url

from config import Config, DB_DIR
from models import db, Admin
from database import seed_database


def _preflight_check_sqlite(app):
    """
    Try opening the SQLite file directly before Flask-SQLAlchemy does, so we can
    give a clear, specific error instead of a raw SQLAlchemy traceback if it fails.
    """
    uri = app.config["SQLALCHEMY_DATABASE_URI"]
    if not uri.startswith("sqlite"):
        return
    db_file = make_url(uri).database
    if not db_file or db_file == ":memory:":
        return

    os.makedirs(os.path.dirname(os.path.abspath(db_file)) or ".", exist_ok=True)

    try:
        conn = sqlite3.connect(db_file)
        conn.execute("PRAGMA schema_version")
        conn.close()
    except sqlite3.OperationalError as e:
        abs_path = os.path.abspath(db_file)
        onedrive_hint = ""
        if "onedrive" in abs_path.lower():
            onedrive_hint = (
                "\n\n>>> Your project folder is inside OneDrive ('OneDrive' appears in the path).\n"
                ">>> OneDrive actively syncs and locks files, which is a well-known cause of exactly\n"
                ">>> this error with SQLite. The fix: move this project folder to a location OUTSIDE\n"
                ">>> OneDrive -- for example C:\\Projects\\portfolio -- and run it from there instead."
            )
        raise RuntimeError(
            f"\n\nCannot open the SQLite database file at:\n  {abs_path}\n\n"
            f"Original error: {e}{onedrive_hint}\n\n"
            "Other possible causes: antivirus blocking file creation, or the folder is read-only.\n"
        ) from e


def _ensure_local_dirs(app):
    """
    Create local database/upload folders if possible. On read-only,
    ephemeral filesystems (Vercel and other serverless platforms) these
    writes will fail -- that's fine as long as DATABASE_URL and
    CLOUDINARY_URL are configured to point at external services, so we
    swallow the error instead of crashing the app on cold start.
    """
    for path in (DB_DIR, app.config["UPLOAD_FOLDER_PROJECTS"], app.config["UPLOAD_FOLDER_RESUME"]):
        try:
            os.makedirs(path, exist_ok=True)
        except OSError:
            pass


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    _ensure_local_dirs(app)

    _preflight_check_sqlite(app)

    db.init_app(app)
    CSRFProtect(app)

    login_manager = LoginManager()
    login_manager.login_view = "admin.login"
    login_manager.login_message = "🔒 Restricted area — only Gopinath S can access this page. Please log in to continue."
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(Admin, int(user_id))

    from routes import main_bp
    from admin_routes import admin_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.template_global()
    def asset_url(path):
        """Project images may be a local static path or a full Cloudinary URL — resolve either."""
        from flask import url_for
        from utils import is_external_url
        if not path:
            path = "images/projects/placeholder.png"
        return path if is_external_url(path) else url_for("static", filename=path)

    with app.app_context():
        seed_database(app)

    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template("404.html"), 404

    @app.context_processor
    def inject_globals():
        from flask import url_for
        from models import SiteSettings
        from datetime import datetime
        from utils import is_external_url
        s = SiteSettings.get()

        if s.profile_photo_url and is_external_url(s.profile_photo_url):
            profile_photo_url = s.profile_photo_url
        else:
            profile_photo_url = url_for("static", filename="images/profile.png")

        return {
            "CURRENT_YEAR": datetime.utcnow().year,
            "SITE_NAME": app.config["SITE_NAME"],
            "SITE_AUTHOR": app.config["SITE_AUTHOR"],
            "SITE_TAGLINE": app.config["SITE_TAGLINE"],
            "SITE_EMAIL": s.email,
            "SITE_PHONE": s.phone,
            "SITE_WHATSAPP": s.whatsapp,
            "SOCIAL_GITHUB": s.github_url,
            "SOCIAL_LINKEDIN": s.linkedin_url,
            "SOCIAL_INSTAGRAM": s.instagram_url,
            "HERO_GREETING": s.hero_greeting,
            "HERO_NAME": s.hero_name,
            "HERO_DESC": s.hero_desc,
            "ABOUT_STORY_1": s.about_story_1,
            "ABOUT_STORY_2": s.about_story_2,
            "ABOUT_MISSION": s.about_mission,
            "ABOUT_VISION": s.about_vision,
            "PROFILE_PHOTO_URL": profile_photo_url,
        }

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
