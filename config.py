import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_DIR = os.path.join(BASE_DIR, "database")
# SQLite URIs require forward slashes even on Windows -- os.path.join() uses
# backslashes there, which breaks "sqlite:///C:\path\..." style URIs and
# causes "unable to open database file". Force forward slashes here.
DB_PATH = os.path.join(DB_DIR, "portfolio.db").replace("\\", "/")

# Serverless platforms like Vercel ship a READ-ONLY filesystem (except /tmp,
# which is wiped between invocations) and give every request a fresh
# container, so a local SQLite file or locally-saved uploads are NOT
# persistent there. Set DATABASE_URL (e.g. a Postgres URL from Neon /
# Supabase / Vercel Postgres) and CLOUDINARY_URL in your environment for
# production/Vercel deployments. Without them, the app falls back to local
# SQLite + local file uploads, which works for local development only.
IS_SERVERLESS = bool(os.environ.get("VERCEL")) or bool(os.environ.get("AWS_LAMBDA_FUNCTION_NAME"))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-this-in-production")

    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", f"sqlite:///{DB_PATH}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER_PROJECTS = os.path.join(BASE_DIR, "static", "images", "projects")
    UPLOAD_FOLDER_PROFILE = os.path.join(BASE_DIR, "static", "images")
    UPLOAD_FOLDER_RESUME = os.path.join(BASE_DIR, "static", "resume")
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
    ALLOWED_RESUME_EXTENSIONS = {"pdf"}
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB upload limit

    # File storage backend for user uploads (project images, profile photo, resume).
    # "cloudinary" is used automatically whenever CLOUDINARY_URL is set in the
    # environment; otherwise uploads are saved to local disk (dev only -- do
    # NOT rely on this in production on Vercel, the filesystem there is
    # read-only and not persistent).
    CLOUDINARY_URL = os.environ.get("CLOUDINARY_URL", "")
    STORAGE_BACKEND = "cloudinary" if CLOUDINARY_URL else "local"

    ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
    # Default password is "ChangeMe123!" -- change this immediately via .env or admin panel
    ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH", "")

    WTF_CSRF_ENABLED = True

    SITE_NAME = "Gopinath S | Fresher Python Full Stack Developer"
    SITE_AUTHOR = "Gopinath S"
    SITE_TAGLINE = "Fresher / Entry-Level IT Professional"
    SITE_EMAIL = os.environ.get("SITE_EMAIL", "youremail@example.com")
    SITE_PHONE = os.environ.get("SITE_PHONE", "+91 00000 00000")
    SITE_WHATSAPP = os.environ.get("SITE_WHATSAPP", "910000000000")
    SOCIAL_GITHUB = os.environ.get("SOCIAL_GITHUB", "https://github.com/yourusername")
    SOCIAL_LINKEDIN = os.environ.get("SOCIAL_LINKEDIN", "https://linkedin.com/in/yourusername")
    SOCIAL_INSTAGRAM = os.environ.get("SOCIAL_INSTAGRAM", "https://instagram.com/yourusername")
