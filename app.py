from flask import Flask, render_template, request, jsonify
import json
import os

app = Flask(__name__)

FILE_USER = "users.json"

def load_users():
    if not os.path.exists(FILE_USER):
        return {}
    try:
        with open(FILE_USER, "r") as f:
            return json.load(f)
    except:
        return {}

def save_users(users):
    with open(FILE_USER, "w") as f:
        json.dump(users, f)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/lapor', methods=['GET', 'POST'])
def lapor():
    return render_template('lapor.html')

# --- BARU: Daftar disimpan di server ---
@app.route('/api/daftar', methods=['POST'])
def api_daftar():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    nama = data.get('nama', '')
    if not username or not password:
        return jsonify({"ok": False, "pesan": "Username dan password harus diisi"})
    users = load_users()
    if username in users:
        return jsonify({"ok": False, "pesan": "Username sudah dipakai, ganti yang lain"})
    users[username] = {"password": password, "nama": nama}
    save_users(users)
    return jsonify({"ok": True})

# --- BARU: Login cek ke server ---
@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    users = load_users()
    if username in users and users[username]["password"] == password:
        return jsonify({"ok": True, "nama": users[username]["nama"]})
    return jsonify({"ok": False, "pesan": "Username atau Password Salah!"})

if __name__ == '__main__':
    app.run(debug=True)
