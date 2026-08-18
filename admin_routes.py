from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user

from models import db, Admin, Project, Message, SiteSettings, Education
from forms import (LoginForm, ChangePasswordForm, ProjectForm, EducationForm,
                    SiteContentForm, ResumeUploadForm, ProfilePhotoForm)
from utils import compress_and_save_image, save_resume, save_profile_photo, is_external_url
import os

admin_bp = Blueprint("admin", __name__)


def _flash_form_errors(form):
    """Show exactly which fields failed instead of a generic 'please correct errors' message."""
    for field_name, errors in form.errors.items():
        label = getattr(form, field_name).label.text if hasattr(form, field_name) else field_name
        for err in errors:
            flash(f"{label}: {err}", "danger")


def save_upload(file_storage, folder, allowed_ext):
    """Compressed image upload (used for project photos)."""
    return compress_and_save_image(file_storage, folder)


def _resolve_project_image(saved):
    """save_upload() returns either a full URL (Cloudinary) or a local filename."""
    if not saved:
        return None
    return saved if is_external_url(saved) else f"images/projects/{saved}"


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        admin = Admin.query.filter_by(username=form.username.data).first()
        if admin and admin.check_password(form.password.data):
            login_user(admin, remember=form.remember.data)
            flash("Welcome back!", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("admin.dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("admin/login.html", form=form)


@admin_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@login_required
def dashboard():
    stats = {
        "total_projects": Project.query.count(),
        "total_messages": Message.query.count(),
        "unread_messages": Message.query.filter_by(is_read=False).count(),
        "total_education": Education.query.count(),
    }
    recent_messages = Message.query.order_by(Message.created_at.desc()).limit(5).all()
    return render_template("admin/dashboard.html", stats=stats, recent_messages=recent_messages)


# ---------------- Projects CRUD ----------------

@admin_bp.route("/projects")
@login_required
def manage_projects():
    all_projects = Project.query.order_by(Project.order).all()
    return render_template("admin/projects.html", projects=all_projects, form=ProjectForm())


@admin_bp.route("/projects/add", methods=["POST"])
@login_required
def add_project():
    form = ProjectForm()
    if form.validate_on_submit():
        image_path = "images/projects/placeholder.png"
        if form.image.data:
            saved = save_upload(form.image.data, current_app.config["UPLOAD_FOLDER_PROJECTS"],
                                 current_app.config["ALLOWED_IMAGE_EXTENSIONS"])
            resolved = _resolve_project_image(saved)
            if resolved:
                image_path = resolved

        project = Project(
            title=form.title.data, description=form.description.data, category=form.category.data,
            tech_stack=form.tech_stack.data, github_url=form.github_url.data, live_url=form.live_url.data,
            featured=form.featured.data, image=image_path,
        )
        db.session.add(project)
        db.session.commit()
        flash("Project added successfully.", "success")
    else:
        _flash_form_errors(form)
    return redirect(url_for("admin.manage_projects"))


@admin_bp.route("/projects/<int:project_id>/edit", methods=["POST"])
@login_required
def edit_project(project_id):
    project = Project.query.get_or_404(project_id)
    form = ProjectForm()
    if form.validate_on_submit():
        project.title = form.title.data
        project.description = form.description.data
        project.category = form.category.data
        project.tech_stack = form.tech_stack.data
        project.github_url = form.github_url.data
        project.live_url = form.live_url.data
        project.featured = form.featured.data
        if form.image.data:
            saved = save_upload(form.image.data, current_app.config["UPLOAD_FOLDER_PROJECTS"],
                                 current_app.config["ALLOWED_IMAGE_EXTENSIONS"])
            resolved = _resolve_project_image(saved)
            if resolved:
                project.image = resolved
        db.session.commit()
        flash("Project updated successfully.", "success")
    else:
        _flash_form_errors(form)
    return redirect(url_for("admin.manage_projects"))


@admin_bp.route("/projects/<int:project_id>/delete", methods=["POST"])
@login_required
def delete_project(project_id):
    project = Project.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()
    flash("Project deleted.", "info")
    return redirect(url_for("admin.manage_projects"))


# ---------------- Messages ----------------

@admin_bp.route("/messages")
@login_required
def manage_messages():
    all_messages = Message.query.order_by(Message.created_at.desc()).all()
    return render_template("admin/messages.html", messages=all_messages)


@admin_bp.route("/messages/<int:message_id>/read", methods=["POST"])
@login_required
def mark_read(message_id):
    msg = Message.query.get_or_404(message_id)
    msg.is_read = True
    db.session.commit()
    return redirect(url_for("admin.manage_messages"))


@admin_bp.route("/messages/<int:message_id>/replied", methods=["POST"])
@login_required
def mark_replied(message_id):
    msg = Message.query.get_or_404(message_id)
    msg.replied = True
    db.session.commit()
    return redirect(url_for("admin.manage_messages"))


@admin_bp.route("/messages/<int:message_id>/delete", methods=["POST"])
@login_required
def delete_message(message_id):
    msg = Message.query.get_or_404(message_id)
    db.session.delete(msg)
    db.session.commit()
    flash("Message deleted.", "info")
    return redirect(url_for("admin.manage_messages"))


# ---------------- Education CRUD ----------------

@admin_bp.route("/education")
@login_required
def manage_education():
    all_education = Education.query.order_by(Education.order).all()
    return render_template("admin/education.html", education=all_education, form=EducationForm())


@admin_bp.route("/education/add", methods=["POST"])
@login_required
def add_education():
    form = EducationForm()
    if form.validate_on_submit():
        max_order = db.session.query(db.func.max(Education.order)).scalar() or 0
        edu = Education(
            degree=form.degree.data, institution=form.institution.data,
            period=form.period.data, description=form.description.data, order=max_order + 1,
        )
        db.session.add(edu)
        db.session.commit()
        flash("Education entry added successfully.", "success")
    else:
        _flash_form_errors(form)
    return redirect(url_for("admin.manage_education"))


@admin_bp.route("/education/<int:education_id>/edit", methods=["POST"])
@login_required
def edit_education(education_id):
    edu = Education.query.get_or_404(education_id)
    form = EducationForm()
    if form.validate_on_submit():
        edu.degree = form.degree.data
        edu.institution = form.institution.data
        edu.period = form.period.data
        edu.description = form.description.data
        db.session.commit()
        flash("Education entry updated successfully.", "success")
    else:
        _flash_form_errors(form)
    return redirect(url_for("admin.manage_education"))


@admin_bp.route("/education/<int:education_id>/delete", methods=["POST"])
@login_required
def delete_education(education_id):
    edu = Education.query.get_or_404(education_id)
    db.session.delete(edu)
    db.session.commit()
    flash("Education entry deleted.", "info")
    return redirect(url_for("admin.manage_education"))


# ---------------- Site Content (Hero / About / Contact info) ----------------

@admin_bp.route("/content", methods=["GET", "POST"])
@login_required
def site_content():
    settings = SiteSettings.get()
    form = SiteContentForm(obj=settings)
    if form.validate_on_submit():
        form.populate_obj(settings)
        db.session.commit()
        flash("Site content updated successfully.", "success")
        return redirect(url_for("admin.site_content"))
    elif request.method == "POST":
        _flash_form_errors(form)
    return render_template("admin/content.html", form=form, photo_form=ProfilePhotoForm())


@admin_bp.route("/profile-photo", methods=["POST"])
@login_required
def upload_profile_photo():
    form = ProfilePhotoForm()
    if form.validate_on_submit():
        result = save_profile_photo(form.photo.data, current_app.config["UPLOAD_FOLDER_PROFILE"])
        settings = SiteSettings.get()
        settings.profile_photo_url = result or ""
        db.session.commit()
        flash("Homepage photo updated successfully.", "success")
    else:
        _flash_form_errors(form)
    return redirect(url_for("admin.site_content"))


# ---------------- Resume ----------------

@admin_bp.route("/resume", methods=["GET", "POST"])
@login_required
def resume():
    form = ResumeUploadForm()
    if form.validate_on_submit():
        result = save_resume(form.resume_file.data, current_app.config["UPLOAD_FOLDER_RESUME"])
        if result is not None:
            settings = SiteSettings.get()
            settings.resume_url = result
            db.session.commit()
            flash("Resume updated successfully.", "success")
        else:
            flash("Please upload a valid PDF file.", "danger")
        return redirect(url_for("admin.resume"))
    return render_template("admin/resume.html", form=form)


# ---------------- Account ----------------

@admin_bp.route("/account", methods=["GET", "POST"])
@login_required
def account():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash("Current password is incorrect.", "danger")
        elif form.new_password.data != form.confirm_password.data:
            flash("New passwords do not match.", "danger")
        else:
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash("Password updated successfully.", "success")
            return redirect(url_for("admin.account"))
    return render_template("admin/account.html", form=form)
