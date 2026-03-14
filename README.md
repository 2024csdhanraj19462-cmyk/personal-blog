# Flask Personal Blog

A beginner-friendly Flask blog with full CRUD, sessions, and email sharing.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up environment variables
cp .env.example .env
# Edit .env with your Gmail credentials

# 3. Run the app
flask --app app run --debug

# 4. Open http://127.0.0.1:5000
```

## Admin Access

Go to `/admin` and enter password: **admin123**

## Project Structure

```
personal_blog/
├── app.py              # Routes, CRUD logic, in-memory posts list
├── config.py           # App configuration
├── requirements.txt
├── .env.example        # Copy to .env and fill in credentials
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── post.html
│   ├── 404.html
│   └── admin/
│       ├── login.html
│       ├── list.html
│       ├── create.html
│       └── edit.html
└── static/css/
    └── custom.css
```

## Email Setup (Gmail)

1. Enable 2-Factor Authentication on your Google account
2. Generate an App Password: Google Account → Security → App Passwords
3. Add to your `.env`:

```
MAIL_USERNAME=you@gmail.com
MAIL_PASSWORD=your-16-char-app-password
```

> **Note:** Posts are stored in memory. All data resets when the server restarts.
