"""
Database initialization and sample data seeding.
Run automatically on first app start if the database is empty.
"""
from models import db, Admin, Project, Skill, Education, SiteSettings


def seed_database(app):
    with app.app_context():
        db.create_all()

        # ---- Admin account ----
        if Admin.query.count() == 0:
            admin = Admin(username=app.config["ADMIN_USERNAME"])
            # Default password - CHANGE THIS after first login via Admin > Change Password
            admin.set_password("ChangeMe123!")
            db.session.add(admin)

        # ---- Sample skills ----
        if Skill.query.count() == 0:
            skills = [
                ("Python", "Backend", 90, "fa-brands fa-python"),
                ("Flask", "Backend", 88, "fa-solid fa-flask"),
                ("SQL", "Database", 82, "fa-solid fa-database"),
                ("SQLite", "Database", 85, "fa-solid fa-database"),
                ("HTML5", "Frontend", 92, "fa-brands fa-html5"),
                ("CSS3", "Frontend", 88, "fa-brands fa-css3-alt"),
                ("JavaScript", "Frontend", 78, "fa-brands fa-js"),
                ("Bootstrap", "Frontend", 85, "fa-brands fa-bootstrap"),
                ("Streamlit", "Tools", 80, "fa-solid fa-chart-line"),
                ("Git & GitHub", "Tools", 87, "fa-brands fa-git-alt"),
                ("REST APIs", "Backend", 78, "fa-solid fa-diagram-project"),
                ("Problem Solving", "Soft Skills", 90, "fa-solid fa-lightbulb"),
            ]
            for i, (name, cat, prof, icon) in enumerate(skills):
                db.session.add(Skill(name=name, category=cat, proficiency=prof, icon=icon, order=i))

        # ---- Sample projects ----
        if Project.query.count() == 0:
            sample_projects = [
                ("E-Commerce Dashboard", "A Flask-based admin dashboard for tracking sales, inventory and customers in real time.",
                 "Dashboard", "Python, Flask, SQLite, Chart.js", True),
                ("Automated Report Generator", "A Python automation tool that reads CSV data and generates formatted PDF/Excel reports.",
                 "Automation", "Python, Pandas, OpenPyXL", True),
                ("Personal Portfolio CMS", "A Flask-powered portfolio website with a custom admin panel for managing content without touching code.",
                 "Flask", "Python, Flask, SQLAlchemy, Bootstrap", True),
                ("Student Result Management System", "A web app for schools to manage student records, grades and generate report cards.",
                 "Web", "Python, Flask, SQLite, HTML/CSS", False),
                ("Streamlit Data Explorer", "An interactive data analysis app for uploading CSVs and visualizing trends instantly.",
                 "Dashboard", "Python, Streamlit, Pandas, Plotly", False),
                ("Expense Tracker API", "A REST API for tracking personal expenses with category-wise analytics.",
                 "Flask", "Python, Flask, SQLite, JWT", False),
            ]
            for i, (title, desc, cat, tech, featured) in enumerate(sample_projects):
                db.session.add(Project(
                    title=title, description=desc, category=cat, tech_stack=tech,
                    featured=featured, order=i, image="images/projects/placeholder.png"
                ))

        # ---- Sample education ----
        if Education.query.count() == 0:
            education = [
                ("B.Tech / B.E, Computer Science (or relevant field)", "Your College / University Name", "2022 — 2026",
                 "Focused on programming fundamentals, databases, and web development while building personal projects on the side."),
                ("Self-Directed Learning", "Online Courses & Documentation", "Ongoing",
                 "Continuously learning Flask internals, cloud deployment, and modern frontend tooling through hands-on projects."),
            ]
            for i, (degree, institution, period, desc) in enumerate(education):
                db.session.add(Education(degree=degree, institution=institution, period=period,
                                          description=desc, order=i))

        # ---- Site settings (singleton) ----
        if SiteSettings.query.get(1) is None:
            db.session.add(SiteSettings(id=1))

        db.session.commit()
