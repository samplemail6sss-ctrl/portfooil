from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class Admin(UserMixin, db.Model):
    __tablename__ = "admin"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Project(db.Model):
    __tablename__ = "project"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(60), nullable=False, default="Python")
    tech_stack = db.Column(db.String(300), nullable=False, default="")
    image = db.Column(db.String(255), nullable=False, default="images/projects/placeholder.png")
    github_url = db.Column(db.String(300), nullable=True)
    live_url = db.Column(db.String(300), nullable=True)
    featured = db.Column(db.Boolean, default=False)
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def tech_list(self):
        return [t.strip() for t in self.tech_stack.split(",") if t.strip()]


class Message(db.Model):
    __tablename__ = "message"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(200), nullable=False, default="")
    body = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    replied = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Skill(db.Model):
    __tablename__ = "skill"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(60), nullable=False, default="Backend")
    proficiency = db.Column(db.Integer, default=80)  # 0-100
    icon = db.Column(db.String(100), nullable=False, default="fa-solid fa-code")
    order = db.Column(db.Integer, default=0)


class SiteSettings(db.Model):
    """Singleton table (always id=1) holding editable homepage/about text and contact info."""
    __tablename__ = "site_settings"

    id = db.Column(db.Integer, primary_key=True)

    hero_greeting = db.Column(db.String(40), default="HI, I'M")
    hero_name = db.Column(db.String(80), default="GOPINATH S")
    hero_desc = db.Column(db.Text, default="I build solutions that make impact.")

    about_story_1 = db.Column(db.Text, default="I'm a Python Full Stack Developer specializing in Flask.")
    about_story_2 = db.Column(db.Text, default="As a fresher entering the software industry, I bring hands-on project experience, strong fundamentals, and a genuine eagerness to learn.")
    about_mission = db.Column(db.String(200), default="Build reliable software that solves real problems, simply.")
    about_vision = db.Column(db.String(200), default="Grow into a full-stack engineer trusted with complex products.")

    email = db.Column(db.String(150), default="youremail@example.com")
    phone = db.Column(db.String(40), default="+91 00000 00000")
    whatsapp = db.Column(db.String(20), default="910000000000")
    github_url = db.Column(db.String(300), default="https://github.com/yourusername")
    linkedin_url = db.Column(db.String(300), default="https://linkedin.com/in/yourusername")
    instagram_url = db.Column(db.String(300), default="https://instagram.com/yourusername")

    # When empty, templates fall back to the bundled static/images/profile.png
    # and static/resume/resume.pdf. When an upload happens through a configured
    # external storage backend (e.g. Cloudinary), the returned URL is stored here.
    profile_photo_url = db.Column(db.String(500), default="")
    resume_url = db.Column(db.String(500), default="")

    @staticmethod
    def get():
        settings = SiteSettings.query.get(1)
        if not settings:
            settings = SiteSettings(id=1)
            db.session.add(settings)
            db.session.commit()
        return settings


class Education(db.Model):
    __tablename__ = "education"

    id = db.Column(db.Integer, primary_key=True)
    degree = db.Column(db.String(150), nullable=False)
    institution = db.Column(db.String(150), nullable=False, default="")
    period = db.Column(db.String(60), nullable=False, default="")
    description = db.Column(db.Text, nullable=False, default="")
    order = db.Column(db.Integer, default=0)
