from flask import Flask, render_template, request, redirect, session
from db import get_db_connection

app = Flask(__name__)
app.secret_key = "secret123"

def init_auth_table():
    """Create moderators table if not exists"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(open("schema_auth.sql").read())
    conn.commit()
    conn.close()

init_auth_table()

def table_exists():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES LIKE 'confessions'")
    exists = cursor.fetchone() is not None
    conn.close()
    return exists


@app.route("/", methods=["GET", "POST"])
def feed():
    table_available = table_exists()
    confessions = []

    if table_available:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        if request.method == "POST":
            message = request.form["message"]
            cursor.execute(
                "INSERT INTO confessions (message) VALUES (%s)",
                (message,)
            )
            conn.commit()

        cursor.execute(
            "SELECT * FROM confessions ORDER BY created_at DESC"
        )
        confessions = cursor.fetchall()
        conn.close()

    return render_template(
    "feed.html",
    table_available=table_available,
    #is_admin=session.get("admin", False), #not needed in jinja
    confessions=confessions
    )



@app.route("/enable")
def enable_confessions():
    if not session.get("admin"):
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(open("schema_confessions.sql").read())
    conn.commit()
    conn.close()
    return redirect("/")



@app.route("/disable")
def disable_confessions():
    if not session.get("admin"):
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS confessions")
    conn.commit()
    conn.close()
    return redirect("/")


@app.route("/delete/<int:id>")
def delete_confession(id):
    if not session.get("admin"):
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM confessions WHERE id = %s",
        (id,)
    )
    conn.commit()
    conn.close()
    return redirect("/")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM moderators WHERE username=%s AND password=%s",
            (username, password)
        )
        moderator = cursor.fetchone()
        conn.close()

        if moderator:
            session["admin"] = True
            return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
