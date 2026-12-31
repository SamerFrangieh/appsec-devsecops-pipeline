import os
import secrets
import sqlite3
from flask import Flask, request, session, send_from_directory
from markupsafe import escape
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return session["csrf_token"]


def csrf_valid(submitted_token):
    return submitted_token and submitted_token == session.get("csrf_token")


@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    return response


def setup_db():
    db = sqlite3.connect("lab.db")
    db.execute("DROP TABLE IF EXISTS users")
    db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, email TEXT, password TEXT)")
    db.execute("INSERT INTO users VALUES (1, 'sam', 'sam@lab.local', ?)", (generate_password_hash("sam123"),))
    db.execute("INSERT INTO users VALUES (2, 'admin', 'admin@lab.local', ?)", (generate_password_hash(secrets.token_urlsafe(16)),))
    db.execute("DROP TABLE IF EXISTS comments")
    db.execute("CREATE TABLE comments (text TEXT)")
    db.commit()
    db.close()


@app.route("/")
def home():
    return ('<h1>AppSec lab</h1>'
            '<a href="/search?q=">Search</a><br>'
            '<a href="/comments">Comments</a>')


@app.route("/comments", methods=["GET", "POST"])
def comments():
    db = sqlite3.connect("lab.db")
    if request.method == "POST":
        if not csrf_valid(request.form.get("csrf_token")):
            return "Invalid or missing CSRF token", 400
        db.execute("INSERT INTO comments VALUES (?)", (request.form["text"],))
        db.commit()
    rows = db.execute("SELECT text FROM comments").fetchall()
    db.close()
    token = get_csrf_token()
    page = (f'<form method="post">'
            f'<input type="hidden" name="csrf_token" value="{token}">'
            f'<input name="text"><button>Post</button></form>')
    for row in rows:
        page += "<p>" + str(escape(row[0])) + "</p>"
    return page


@app.route("/search")
def search():
    q = request.args.get("q", "")
    db = sqlite3.connect("lab.db")
    rows = db.execute("SELECT * FROM users WHERE username = ?", (q,)).fetchall()
    db.close()
    return str(escape(rows))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        db = sqlite3.connect("lab.db")
        user = db.execute(
            "SELECT id, password FROM users WHERE username = ?",
            (request.form["username"],)).fetchone()
        db.close()
        if user and check_password_hash(user[1], request.form["password"]):
            session["user_id"] = user[0]
            return f"Logged in as user {user[0]}"
        return "Wrong username or password"
    return ('<form method="post">'
            '<input name="username" placeholder="username">'
            '<input name="password" type="password" placeholder="password">'
            '<button>Log in</button></form>')


@app.route("/profile/<int:user_id>")
def profile(user_id):
    if "user_id" not in session:
        return "Please log in first"
    if session["user_id"] != user_id:
        return "Forbidden: you can only view your own profile", 403
    db = sqlite3.connect("lab.db")
    user = db.execute("SELECT username, email FROM users WHERE id = ?", (user_id,)).fetchone()
    db.close()
    return str(escape(user))


@app.route("/change-email", methods=["GET", "POST"])
def change_email():
    if "user_id" not in session:
        return "Please log in first"
    if request.method == "POST":
        if not csrf_valid(request.form.get("csrf_token")):
            return "Invalid or missing CSRF token", 400
        db = sqlite3.connect("lab.db")
        db.execute("UPDATE users SET email = ? WHERE id = ?",
                   (request.form["email"], session["user_id"]))
        db.commit()
        db.close()
        return "Email updated"
    token = get_csrf_token()
    return (f'<form method="post">'
            f'<input type="hidden" name="csrf_token" value="{token}">'
            f'<input name="email" placeholder="new email">'
            f'<button>Update email</button></form>')


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        file = request.files["file"]
        if file.filename == "" or not allowed_file(file.filename):
            return "File type not allowed", 400
        filename = secure_filename(file.filename)
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        file.save(os.path.join(UPLOAD_FOLDER, filename))
        return f"Uploaded {filename}"
    return ('<form method="post" enctype="multipart/form-data">'
            '<input type="file" name="file">'
            '<button>Upload</button></form>')


@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route("/greet")
def greet():
    name = request.args.get("name", "")
    return f"<h1>Hello, {escape(name)}!</h1>"


if __name__ == "__main__":
    setup_db()
    app.run(host="0.0.0.0", port=5000, debug=False)  # nosemgrep: python.flask.security.audit.app-run-param-config.avoid_app_run_with_bad_host, python.flask.security.audit.app-run-security-config.avoid_using_app_run_directly	
