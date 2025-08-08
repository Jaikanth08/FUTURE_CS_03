import os
import base64
import sqlite3
from flask import Flask, request, jsonify, send_file
from flask_jwt_extended import JWTManager, create_access_token, jwt_required
from werkzeug.utils import secure_filename
from crypto import encrypt_file, decrypt_file, b64encode, b64decode
from dotenv import load_dotenv

load_dotenv()
MASTER_KEY = base64.b64decode(os.environ.get("MASTER_KEY_BASE64"))
JWT_SECRET = os.environ.get("JWT_SECRET")

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = JWT_SECRET
jwt = JWTManager(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

DB_FILE = "filemeta.db"
conn = sqlite3.connect(DB_FILE)
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT,
    wrapped_key TEXT,
    wrapped_nonce TEXT,
    wrapped_tag TEXT,
    nonce TEXT,
    tag TEXT
)
""")
conn.commit()
conn.close()

@app.route("/")
def index():
    return "✅ Secure File Sharing System API is running"

@app.route("/login", methods=["POST"])
def login():
    creds = request.get_json()
    if creds["username"] == "alice" and creds["password"] == "test":
        token = create_access_token(identity=creds["username"])
        return jsonify(access_token=token), 200
    return jsonify(msg="Invalid credentials"), 401

@app.route("/upload", methods=["POST"])
@jwt_required()
def upload():
    if "file" not in request.files:
        return jsonify(msg="No file provided"), 400
    file = request.files["file"]
    filename = secure_filename(file.filename)
    file_data = file.read()

    enc = encrypt_file(file_data, MASTER_KEY)
    enc_filename = f"{filename}.enc"
    with open(os.path.join(UPLOAD_FOLDER, enc_filename), "wb") as f:
        f.write(enc["ciphertext"])

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
    INSERT INTO files (filename, wrapped_key, wrapped_nonce, wrapped_tag, nonce, tag)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        enc_filename,
        b64encode(enc["wrapped_key"]),
        b64encode(enc["wrapped_nonce"]),
        b64encode(enc["wrapped_tag"]),
        b64encode(enc["nonce"]),
        b64encode(enc["tag"])
    ))
    conn.commit()
    file_id = c.lastrowid
    conn.close()

    return jsonify(msg="File uploaded and encrypted", file_id=file_id), 201

@app.route("/download/<int:file_id>", methods=["GET"])
@jwt_required()
def download(file_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT filename, wrapped_key, wrapped_nonce, wrapped_tag, nonce, tag FROM files WHERE id=?", (file_id,))
    row = c.fetchone()
    conn.close()

    if not row:
        return jsonify(msg="File not found"), 404

    filename, wrapped_key, wrapped_nonce, wrapped_tag, nonce, tag = row
    with open(os.path.join(UPLOAD_FOLDER, filename), "rb") as f:
        ciphertext = f.read()

    enc_data = {
        "ciphertext": ciphertext,
        "wrapped_key": b64decode(wrapped_key),
        "wrapped_nonce": b64decode(wrapped_nonce),
        "wrapped_tag": b64decode(wrapped_tag),
        "nonce": b64decode(nonce),
        "tag": b64decode(tag)
    }

    plaintext = decrypt_file(enc_data, MASTER_KEY)
    output_path = f"decrypted_{filename.replace('.enc','')}"
    with open(output_path, "wb") as f:
        f.write(plaintext)

    return send_file(output_path, as_attachment=True)

if __name__ == "__main__":
    app.run(ssl_context="adhoc")
