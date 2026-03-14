from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from flask_mail import Mail, Message
from config import Config
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

mail = Mail(app)

# ── In-memory storage ──────────────────────────────────────────────
posts = [
    {
        'id': 1,
        'title': 'Welcome to My Blog',
        'content': 'Hello and welcome! This blog was built with Flask as a learning project. '
                   'It shows how you can build a fully functional web app without a database — '
                   'just Python lists, Jinja2 templates, and a little creativity. Enjoy reading!',
        'published': True,
        'created_at': '2026-03-10 09:00:00'
    },
    {
        'id': 2,
        'title': 'Why Flask is Great for Beginners',
        'content': 'Flask is a micro web framework that gets out of your way. It has just enough '
                   'structure to keep things organised without forcing you into a specific pattern. '
                   'In this post we explore routing, templates, and sessions — the three pillars '
                   'every Flask beginner should master first.',
        'published': True,
        'created_at': '2026-03-11 14:30:00'
    },
    {
        'id': 3,
        'title': 'Draft: Upcoming Post Ideas',
        'content': 'This is a draft post only visible to admins. Ideas: deploying to Render, '
                   'adding SQLite persistence, integrating a rich text editor.',
        'published': False,
        'created_at': '2026-03-12 08:00:00'
    },
]
next_id = 4


# ── Helpers ────────────────────────────────────────────────────────
def published_posts():
    return [p for p in posts if p['published']]

def find_post(post_id):
    return next((p for p in posts if p['id'] == post_id), None)

def send_new_post_email(post):
    try:
        msg = Message(
            subject=f"New Post: {post['title']}",
            sender=app.config['MAIL_USERNAME'],
            recipients=app.config['SUBSCRIBERS'],
            body=f"A new post has been published!\n\n{post['title']}\n\n{post['content'][:200]}..."
        )
        mail.send(msg)
    except Exception:
        pass  # Email is optional — don't crash the app

def send_share_email(recipient, post, sender_name):
    try:
        post_url = url_for('post_detail', post_id=post['id'], _external=True)
        msg = Message(
            subject=f"{sender_name} shared a post with you: {post['title']}",
            sender=app.config['MAIL_USERNAME'],
            recipients=[recipient],
            body=f"Hi!\n\n{sender_name} thought you'd enjoy this post:\n\n"
                 f"{post['title']}\n\n{post_url}\n\nHappy reading!"
        )
        mail.send(msg)
        return True
    except Exception:
        return False

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin'):
            flash('Please log in to access the admin panel.', 'warning')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated


# ── Public routes ──────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html', posts=published_posts())

@app.route('/post/<int:post_id>', methods=['GET', 'POST'])
def post_detail(post_id):
    post = find_post(post_id)
    if post is None or not post['published']:
        abort(404)

    if request.method == 'POST':
        recipient = request.form.get('email', '').strip()
        sender_name = request.form.get('name', 'Someone').strip()
        if recipient:
            success = send_share_email(recipient, post, sender_name)
            if success:
                flash('Post shared successfully!', 'success')
            else:
                flash('Could not send email. Check your mail config.', 'danger')
        else:
            flash('Please enter a valid email address.', 'warning')
        return redirect(url_for('post_detail', post_id=post_id))

    return render_template('post.html', post=post)


# ── Admin routes ───────────────────────────────────────────────────
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if session.get('admin'):
        return redirect(url_for('admin_list'))

    if request.method == 'POST':
        password = request.form.get('password', '')
        if password == app.config['ADMIN_PASSWORD']:
            session['admin'] = True
            flash('Welcome back, Admin!', 'success')
            return redirect(url_for('admin_list'))
        else:
            flash('Incorrect password.', 'danger')

    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    flash('Logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/admin/list')
@login_required
def admin_list():
    return render_template('admin/list.html', posts=posts)

@app.route('/admin/create', methods=['GET', 'POST'])
@login_required
def admin_create():
    global next_id
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        published = request.form.get('published') == 'on'

        errors = []
        if not title:
            errors.append('Title is required.')
        if len(title) > 100:
            errors.append('Title must be 100 characters or fewer.')
        if len(content) < 10:
            errors.append('Content must be at least 10 characters.')

        if errors:
            for e in errors:
                flash(e, 'danger')
        else:
            new_post = {
                'id': next_id,
                'title': title,
                'content': content,
                'published': published,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            posts.append(new_post)
            next_id += 1
            if published:
                send_new_post_email(new_post)
            flash(f'Post "{title}" created!', 'success')
            return redirect(url_for('admin_list'))

    return render_template('admin/create.html')

@app.route('/admin/edit/<int:post_id>', methods=['GET', 'POST'])
@login_required
def admin_edit(post_id):
    post = find_post(post_id)
    if post is None:
        abort(404)

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        published = request.form.get('published') == 'on'

        errors = []
        if not title:
            errors.append('Title is required.')
        if len(title) > 100:
            errors.append('Title must be 100 characters or fewer.')
        if len(content) < 10:
            errors.append('Content must be at least 10 characters.')

        if errors:
            for e in errors:
                flash(e, 'danger')
        else:
            post['title'] = title
            post['content'] = content
            post['published'] = published
            flash(f'Post "{title}" updated!', 'success')
            return redirect(url_for('admin_list'))

    return render_template('admin/edit.html', post=post)

@app.route('/admin/delete/<int:post_id>', methods=['POST'])
@login_required
def admin_delete(post_id):
    global posts
    post = find_post(post_id)
    if post is None:
        abort(404)
    posts = [p for p in posts if p['id'] != post_id]
    flash(f'Post "{post["title"]}" deleted.', 'info')
    return redirect(url_for('admin_list'))


# ── Error handlers ─────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run(debug=True)
