import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
CORS(app)


def read_secret(path):
    with open(path, "r") as f:
        return f.read().strip()


def get_connection():
    password_file = os.environ.get("POSTGRES_PASSWORD_FILE")
    password = read_secret(password_file) if password_file else os.environ.get("POSTGRES_PASSWORD")

    return psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "postgres"),
        port=os.environ.get("POSTGRES_PORT", "5432"),
        dbname=os.environ.get("POSTGRES_DB"),
        user=os.environ.get("POSTGRES_USER"),
        password=password,
    )


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/notes", methods=["GET"])
def list_notes():
    user_id = request.args.get("user_id")
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            if user_id:
                cur.execute(
                    "SELECT id, user_id, title, content, created_at, updated_at "
                    "FROM notes WHERE user_id = %s ORDER BY created_at DESC",
                    (user_id,),
                )
            else:
                cur.execute(
                    "SELECT id, user_id, title, content, created_at, updated_at "
                    "FROM notes ORDER BY created_at DESC"
                )
            rows = cur.fetchall()
        return jsonify(rows), 200
    finally:
        conn.close()


@app.route("/notes", methods=["POST"])
def create_note():
    data = request.get_json(force=True)
    user_id = data.get("user_id")
    title = data.get("title")
    content = data.get("content", "")

    if not user_id or not title:
        return jsonify({"error": "user_id and title are required"}), 400

    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "INSERT INTO notes (user_id, title, content) "
                "VALUES (%s, %s, %s) RETURNING id, user_id, title, content, created_at, updated_at",
                (user_id, title, content),
            )
            new_note = cur.fetchone()
        conn.commit()
        return jsonify(new_note), 201
    finally:
        conn.close()


@app.route("/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:A
            cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
            deleted = cur.rowcount
        conn.commit()
        if deleted == 0:
            return jsonify({"error": "note not found"}), 404
        return jsonify({"status": "deleted"}), 200
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
