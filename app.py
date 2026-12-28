import sqlite3
from flask import Flask, request
from markupsafe import escape

app = Flask(__name__)

def setup_db():
    db = sqlite3.connect("lab.db")
    db.execute("DROP TABLE IF EXISTS users")
    db.execute("CREATE TABLE users (username TEXT, email TEXT)")
    db.execute("INSERT INTO users VALUES ('sam', 'sam@lab.local')")
    db.execute("INSERT INTO users VALUES ('admin', 'admin@lab.local')")
    db.execute("DROP TABLE IF EXISTS comments")
    db.execute("CREATE TABLE comments (text TEXT)")
    db.commit()
    db.close()

@app.route("/")
def home():
    return "AppSec lab is running"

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

if __name__ == "__main__":
    setup_db()
    app.run(host="127.0.0.1", port=5000)
