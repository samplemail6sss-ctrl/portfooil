from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, send_from_directory
from models import db, Project, Skill, Education, Message, SiteSettings
from forms import ContactForm
from utils import is_external_url

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    featured_projects = Project.query.filter_by(featured=True).order_by(Project.order).limit(6).all()
    return render_template("index.html", featured_projects=featured_projects)


@main_bp.route("/about")
def about():
    education = Education.query.order_by(Education.order).all()
    return render_template("about.html", education=education)


@main_bp.route("/skills")
def skills():
    all_skills = Skill.query.order_by(Skill.category, Skill.order).all()
    categories = {}
    for s in all_skills:
        categories.setdefault(s.category, []).append(s)
    return render_template("skills.html", categories=categories)


@main_bp.route("/projects")
def projects():
    category = request.args.get("category", "All")
    search = request.args.get("q", "").strip()

    query = Project.query
    if category != "All":
        query = query.filter_by(category=category)
    if search:
        query = query.filter(Project.title.ilike(f"%{search}%"))

    all_projects = query.order_by(Project.order).all()
    categories = ["All"] + sorted({p.category for p in Project.query.all()})
    return render_template("projects.html", projects=all_projects, categories=categories,
                            active_category=category, search=search)


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        msg = Message(
            name=form.name.data,
            email=form.email.data,
            subject=form.subject.data or "No subject",
            body=form.body.data,
        )
        db.session.add(msg)
        db.session.commit()
        flash("Your message has been sent successfully. I'll get back to you soon!", "success")
        return redirect(url_for("main.contact"))
    return render_template("contact.html", form=form)


@main_bp.route("/resume")
def resume():
    settings = SiteSettings.get()
    if settings.resume_url and is_external_url(settings.resume_url):
        return redirect(settings.resume_url)
    return send_from_directory(current_app.config["UPLOAD_FOLDER_RESUME"], "resume.pdf", as_attachment=True)
