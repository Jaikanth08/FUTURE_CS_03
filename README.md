# FUTURE_CS_03

# 🔐 Future Interns – Cyber Security Internship  
## Task 3 – Secure File Sharing System (FUTURE_CS_03)

This repository contains my submission for **Task 3** of the **Cyber Security Internship** by **Future Interns**.  
The task involves creating a secure file upload/download portal with **AES encryption** to protect files both at rest and in transit.

---

## 📌 Objective
To design and implement a secure file sharing system where:
- Files are **encrypted before storage**.
- Files are **decrypted only upon download**.
- Communication uses **HTTPS** for encryption in transit.
- Encryption keys are handled securely.

---

## 🧰 Tools Used
- **Kali Linux** (Virtual Machine)
- **Python 3.13**
- **Flask** – Web framework
- **PyCryptodome** – AES encryption library
- **Flask-JWT-Extended** – Authentication with JWT tokens
- **SQLite** – Metadata storage
- **curl / Postman** – API testing
- **OpenSSL** – Auto-generated SSL certificate (Werkzeug adhoc)
- **Git & GitHub** – Version control

---

## ⚙️ Setup & Installation

```bash
# 1. Clone repository or create project folder
mkdir ~/secure-file-share && cd ~/secure-file-share

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install flask flask-jwt-extended pycryptodome python-dotenv cryptography

# 4. Create .env file
echo "MASTER_KEY_BASE64=$(python3 -c 'import os,base64; print(base64.b64encode(os.urandom(32)).decode())')" >> .env
echo "JWT_SECRET=your_jwt_secret_here" >> .env

# 5. Add app.py and crypto.py (from this repo)

# 6. Run the server
python app.py
