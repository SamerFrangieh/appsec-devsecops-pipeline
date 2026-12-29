import sqlite3
from flask import Flask, request, session
import os
from flask import send_from_directory
from markupsafe import escape

app = Flask(__name__)
app.secret_key = "dev123"

def setup_db():
    db = sqlite3.connect("lab.db")
    db.execute("DROP TABLE IF EXISTS users")
    db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, email TEXT, password TEXT)")
    db.execute("INSERT INTO users VALUES (1, 'sam', 'sam@lab.local', 'sam123')")
    db.execute("INSERT INTO users VALUES (2, 'admin', 'admin@lab.local', 'admin')")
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
        db.execute("INSERT INTO comments VALUES (?)", (request.form["text"],))
        db.commit()
    rows = db.execute("SELECT text FROM comments").fetchall()
    db.close()
    page = '<form method="post"><input name="text"><button>Post</button></form>'
    for row in rows:
        page += "<p>" + row[0] + "</p>"
    return page

@app.route("/search")
def search():
    q = request.args.get("q", "")
    query = f"SELECT * FROM users WHERE username = '{q}'"
    print(query)
    db = sqlite3.connect("lab.db")
    rows = db.execute(query).fetchall()
    db.close()
    return str(escape(rows))


@app.route("/search-safe")
def search_safe():
    q = request.args.get("q", "")
    query = "SELECT * FROM users WHERE username = ?"
    db = sqlite3.connect("lab.db")
    rows = db.execute(query, (q,)).fetchall()
    db.close()
    return str(escape(rows))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        db = sqlite3.connect("lab.db")
        user = db.execute(
            "SELECT id FROM users WHERE username = ? AND password = ?",
            (request.form["username"], request.form["password"])).fetchone()
        db.close()
        if user:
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
    db = sqlite3.connect("lab.db")
    user = db.execute("SELECT username, email FROM users WHERE id = ?", (user_id,)).fetchone()
    db.close()
    return str(escape(user))

@app.route("/change-email", methods=["GET", "POST"])
def change_email():
    if "user_id" not in session:
        return "Please log in first"
    if request.method == "POST":
        db = sqlite3.connect("lab.db")
        db.execute("UPDATE users SET email = ? WHERE id = ?",
                   (request.form["email"], session["user_id"]))
        db.commit()
        db.close()
        return "Email updated"
    return ('<form method="post">'
            '<input name="email" placeholder="new email">'
            '<button>Update email</button></form>')

UPLOAD_FOLDER = "uploads"
@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        file = request.files["file"]
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        file.save(os.path.join(UPLOAD_FOLDER, file.filename))
        return f"Uploaded {file.filename}"
    return ('<form method="post" enctype="multipart/form-data">'
            '<input type="file" name="file">'
            '<button>Upload</button></form>')

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route("/greet")
def greet():
    name = request.args.get("name", "")
    return f"<h1>Hello, {name}!</h1>"

@app.route("/crash")
def crash():
    return 1 / 0

if __name__ == "__main__":
    setup_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
