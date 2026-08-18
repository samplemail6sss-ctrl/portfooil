import io
import os
import uuid
from flask import current_app
from PIL import Image
from werkzeug.utils import secure_filename

MAX_DIMENSION = 1600  # px, longest side
JPEG_QUALITY = 82


def is_external_url(value):
    """True if a stored path is already a full URL (Cloudinary, S3, etc.) rather than a local static path."""
    return bool(value) and (value.startswith("http://") or value.startswith("https://"))


def _cloudinary_enabled():
    return current_app.config.get("STORAGE_BACKEND") == "cloudinary"


def _cloudinary_upload(file_bytes, resource_type="image", folder="portfolio"):
    """
    Uploads to Cloudinary using the CLOUDINARY_URL env var (auto-read by the SDK).
    Returns the secure_url on success, or None on failure.
    """
    try:
        import cloudinary.uploader
    except ImportError:
        current_app.logger.warning("CLOUDINARY_URL is set but the 'cloudinary' package isn't installed.")
        return None

    try:
        result = cloudinary.uploader.upload(
            file_bytes,
            folder=folder,
            resource_type=resource_type,
            unique_filename=True,
            overwrite=False,
        )
        return result.get("secure_url")
    except Exception as e:
        current_app.logger.error(f"Cloudinary upload failed: {e}")
        return None


def compress_and_save_image(file_storage, folder, max_dimension=MAX_DIMENSION, quality=JPEG_QUALITY):
    """
    Save an uploaded image after resizing (if too large) and compressing.

    Returns:
      - a full URL (str) if the app is using the Cloudinary storage backend
      - a generated local filename (str) if using local disk storage
      - None if the upload was invalid
    """
    filename = secure_filename(file_storage.filename)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in {"png", "jpg", "jpeg", "webp", "gif"}:
        return None

    save_ext = "jpg" if ext == "jpeg" else ext

    try:
        img = Image.open(file_storage.stream)
        if save_ext == "jpg" and img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        if max(img.size) > max_dimension:
            img.thumbnail((max_dimension, max_dimension), Image.LANCZOS)

        save_kwargs = {}
        if save_ext == "jpg":
            save_kwargs = {"quality": quality, "optimize": True}
        elif save_ext == "png":
            save_kwargs = {"optimize": True}
        elif save_ext == "webp":
            save_kwargs = {"quality": quality}

        buffer = io.BytesIO()
        img.save(buffer, format="JPEG" if save_ext == "jpg" else save_ext.upper(), **save_kwargs)
        buffer.seek(0)
    except Exception:
        file_storage.stream.seek(0)
        buffer = io.BytesIO(file_storage.stream.read())

    if _cloudinary_enabled():
        buffer.seek(0)
        return _cloudinary_upload(buffer, resource_type="image", folder="portfolio/images")

    unique_name = f"{uuid.uuid4().hex}.{save_ext}"
    dest_path = os.path.join(folder, unique_name)
    with open(dest_path, "wb") as f:
        f.write(buffer.getvalue())
    return unique_name


def save_profile_photo(file_storage, folder, max_dimension=1200):
    """
    Saves/uploads the homepage profile photo.

    Returns a full URL (Cloudinary) or the local relative static path
    ("images/profile.png") to store on SiteSettings.profile_photo_url.
    """
    try:
        img = Image.open(file_storage.stream)
        if img.mode == "P":
            img = img.convert("RGBA")
        if max(img.size) > max_dimension:
            img.thumbnail((max_dimension, max_dimension), Image.LANCZOS)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        buffer.seek(0)
    except Exception:
        file_storage.stream.seek(0)
        buffer = io.BytesIO(file_storage.stream.read())

    if _cloudinary_enabled():
        buffer.seek(0)
        url = _cloudinary_upload(buffer, resource_type="image", folder="portfolio/profile")
        if url:
            return url

    # Local fallback: fixed filename/location so every template reference
    # (hero, about page) keeps working without any code changes.
    dest_path = os.path.join(folder, "profile.png")
    with open(dest_path, "wb") as f:
        f.write(buffer.getvalue())
    return "images/profile.png"


def save_resume(file_storage, folder):
    """
    Saves/uploads the resume PDF.

    Returns a full URL (Cloudinary) or "" for local disk (meaning: serve the
    bundled static/resume/resume.pdf file), or None if the upload was invalid.
    """
    filename = secure_filename(file_storage.filename)
    if not filename.lower().endswith(".pdf"):
        return None

    if _cloudinary_enabled():
        file_storage.stream.seek(0)
        url = _cloudinary_upload(file_storage.stream.read(), resource_type="raw", folder="portfolio/resume")
        if url:
            return url

    file_storage.stream.seek(0)
    file_storage.save(os.path.join(folder, "resume.pdf"))
    return ""
