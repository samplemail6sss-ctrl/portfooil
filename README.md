# Gopinath S — Fresher Portfolio

A premium, glassmorphism-styled Flask portfolio for a fresher / entry-level IT
professional, with an admin dashboard for managing everything without
touching code.

## Features

- Premium dark, glassmorphism/neon design (Home, About, Skills, Projects, Contact, 404)
- Animated hero with particle background, typing effect, floating tech icons, and interactive portrait tilt
- Project filtering + search
- Contact form saving messages to the database
- Secure, single-owner admin panel (Flask-Login + hashed passwords) accessible via a small lock icon in the nav — not listed as a public page. Includes:
  - Dashboard stats
  - Full CRUD for Projects and Education (add/edit/delete, image upload with automatic compression)
  - Homepage photo upload (replaces the hero/about photo everywhere automatically)
  - Resume upload/replace
  - Editable homepage/about text and contact/social links (Site Content)
  - Message inbox (read/unread, replied, delete)
  - Change password
- CSRF protection, input validation, hashed passwords
- Responsive down to mobile
- Vercel-ready: swap SQLite for Postgres and local uploads for Cloudinary with two environment variables (see below)

## Important: No Database Migrations

This project does not use Flask-Migrate/Alembic. If you pull an updated version with model changes and see a
database error locally, stop the app, delete `database/portfolio.db`, and restart — it recreates automatically.
Back up that file first if you want to keep existing data (messages, projects, education you added).

## Local Setup

Requires Python 3.13.

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # then edit .env with your own values

python run.py
```

Visit `http://localhost:5000`.

**Default admin login:** `admin` / `ChangeMe123!`
Log in at `/admin/login` and change the password immediately from **Admin → Account**.

## First Things To Do

1. Replace `static/images/profile.png` with your real photo (or upload it via Admin → Site Content)
2. Replace `static/resume/resume.pdf` with your real resume (or upload it via Admin → Resume)
3. Update social links, email, phone, WhatsApp number in `.env` or via Admin → Site Content
4. Log in to `/admin` and change the default password
5. Add your real projects and education through the admin panel (or edit `database.py` sample data before first run)

## Project Structure

```
portfolio/
├── app.py                 # App factory, blueprint registration
├── config.py               # Configuration (reads .env)
├── models.py                # SQLAlchemy models
├── forms.py                  # WTForms form definitions
├── routes.py                  # Public site routes
├── admin_routes.py             # Admin panel routes (auth-protected)
├── database.py                  # DB init + sample data seeding
├── utils.py                      # Image compression + storage backend (local/Cloudinary)
├── run.py                        # Local dev entrypoint
├── vercel.json                    # Vercel function config (Vercel auto-detects app.py as the entrypoint)
├── .python-version                 # Pins Python 3.13 for Vercel
├── requirements.txt
├── .env.example
├── templates/
│   ├── base.html            # Public site layout
│   ├── index.html, about.html, skills.html,
│   │   projects.html, contact.html, 404.html
│   └── admin/
│       ├── base.html, login.html, dashboard.html,
│       │   projects.html, education.html, content.html,
│       │   resume.html, messages.html, account.html
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   ├── images/ (profile.png, favicon.png, projects/)
│   └── resume/resume.pdf
└── database/portfolio.db     # local dev only, created automatically on first run
```

## Deploying to Vercel

Vercel auto-detects `app.py` at the project root as the Flask entrypoint —
no wrapper file needed. `.python-version` pins the build to Python 3.13 and
`vercel.json` sets the function's max duration; neither needs editing for a
standard deploy.

Vercel's Python runtime ships a **read-only filesystem** that resets on every
cold start, so this app cannot rely on a local SQLite file or locally-saved
image/resume uploads in production. Two environment variables switch the app
to external, persistent services instead:

### 1. Database — set `DATABASE_URL`

Create a free Postgres database with [Neon](https://neon.tech),
[Supabase](https://supabase.com), or Vercel's own Postgres integration, then
copy its connection string.

### 2. File storage — set `CLOUDINARY_URL`

Create a free [Cloudinary](https://cloudinary.com) account. Your dashboard
shows an **API Environment Variable** in the form
`cloudinary://<api_key>:<api_secret>@<cloud_name>` — copy it as-is.

This covers project images, your profile photo, and your resume PDF. Without
it, uploads made through the admin panel in production will not persist
between requests.

### 3. Deploy

```bash
npm i -g vercel     # if you don't already have the Vercel CLI
vercel login
vercel
```In the Vercel project dashboard (or via `vercel env add`), set:

| Variable | Value |
|---|---|
| `SECRET_KEY` | a long random string |
| `DATABASE_URL` | your Postgres connection string |
| `CLOUDINARY_URL` | your Cloudinary API environment variable |
| `ADMIN_USERNAME` | your admin username (optional, defaults to `admin`) |
| `SITE_EMAIL`, `SITE_PHONE`, `SITE_WHATSAPP` | your contact details |
| `SOCIAL_GITHUB`, `SOCIAL_LINKEDIN`, `SOCIAL_INSTAGRAM` | your profile URLs |

> `psycopg2-binary` (the Postgres driver) installs from a prebuilt wheel on
> Vercel's Linux build environment with no extra setup, even if it failed to
> build from source on your local Windows machine — that's a Windows-only
> quirk (missing `pg_config`) that doesn't apply on Vercel.

Then redeploy (`vercel --prod`). On first request, the app automatically
creates the database tables and a default admin account
(`admin` / `ChangeMe123!`) in your Postgres database — log in and change the
password immediately from **Admin → Account**.

`vercel.json` and `.python-version` are already included and require no changes
for a standard deployment.

## Security Notes

- Change `SECRET_KEY` and the default admin password before deploying publicly.
- Never commit your real `.env` file to Git — it's already covered by `.gitignore`.
- Contact form and admin forms use CSRF tokens (Flask-WTF) automatically.
- Passwords are hashed with Werkzeug's `generate_password_hash` (never stored in plain text).
