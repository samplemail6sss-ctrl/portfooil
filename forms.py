from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, TextAreaField, PasswordField, BooleanField, IntegerField, SelectField
from wtforms.validators import DataRequired, Email, Length, Optional, NumberRange


class ContactForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=150)])
    subject = StringField("Subject", validators=[Optional(), Length(max=200)])
    body = TextAreaField("Message", validators=[DataRequired(), Length(max=3000)])


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember Me")


class ChangePasswordForm(FlaskForm):
    current_password = PasswordField("Current Password", validators=[DataRequired()])
    new_password = PasswordField("New Password", validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField("Confirm New Password", validators=[DataRequired()])


class ProjectForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Description", validators=[DataRequired()])
    category = SelectField(
        "Category",
        choices=[("Python", "Python"), ("Flask", "Flask"), ("Web", "Web App"),
                 ("Automation", "Automation"), ("Dashboard", "Dashboard"), ("Other", "Other")],
    )
    tech_stack = StringField("Technologies (comma separated)", validators=[DataRequired()])
    github_url = StringField("GitHub URL", validators=[Optional(), Length(max=300)])
    live_url = StringField("Live Demo URL", validators=[Optional(), Length(max=300)])
    featured = BooleanField("Featured Project")
    image = FileField("Project Image", validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp"])])


class SiteContentForm(FlaskForm):
    hero_greeting = StringField("Hero Greeting", validators=[DataRequired(), Length(max=40)])
    hero_name = StringField("Hero Name", validators=[DataRequired(), Length(max=80)])
    hero_desc = TextAreaField("Hero Description", validators=[DataRequired()])

    about_story_1 = TextAreaField("About — Story Paragraph 1", validators=[DataRequired()])
    about_story_2 = TextAreaField("About — Story Paragraph 2", validators=[DataRequired()])
    about_mission = StringField("Mission Statement", validators=[DataRequired(), Length(max=200)])
    about_vision = StringField("Vision Statement", validators=[DataRequired(), Length(max=200)])

    email = StringField("Contact Email", validators=[DataRequired(), Email(), Length(max=150)])
    phone = StringField("Phone Number", validators=[DataRequired(), Length(max=40)])
    whatsapp = StringField("WhatsApp Number (digits only, with country code)", validators=[DataRequired(), Length(max=20)])
    github_url = StringField("GitHub URL", validators=[Optional(), Length(max=300)])
    linkedin_url = StringField("LinkedIn URL", validators=[Optional(), Length(max=300)])
    instagram_url = StringField("Instagram URL", validators=[Optional(), Length(max=300)])


class ResumeUploadForm(FlaskForm):
    resume_file = FileField("Resume (PDF only)", validators=[FileRequired(), FileAllowed(["pdf"], "PDF files only")])


class ProfilePhotoForm(FlaskForm):
    photo = FileField("Homepage Photo", validators=[FileRequired(), FileAllowed(["png", "jpg", "jpeg", "webp"])])


class EducationForm(FlaskForm):
    degree = StringField("Degree / Qualification", validators=[DataRequired(), Length(max=150)])
    institution = StringField("Institution / School", validators=[Optional(), Length(max=150)])
    period = StringField("Period (e.g. 2022 — 2026)", validators=[Optional(), Length(max=60)])
    description = TextAreaField("Description", validators=[Optional()])
