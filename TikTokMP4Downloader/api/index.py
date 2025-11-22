# api/index.py
from flask import Flask, request, jsonify, render_template_string, send_from_directory
import secrets
from datetime import datetime, timedelta
import sqlite3
import os

app = Flask(__name__)
DB_FILE = 'database.db'

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS api_keys (key TEXT PRIMARY KEY, expiry DATE)''')
    c.execute('''CREATE TABLE IF NOT EXISTS downloads (id INTEGER PRIMARY KEY AUTOINCREMENT, link TEXT, count INTEGER DEFAULT 0, last_download DATE)''')
    conn.commit()
    conn.close()

init_db()

def check_key(key):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT expiry FROM api_keys WHERE key=?", (key,))
    row = c.fetchone()
    conn.close()
    if row:
        return datetime.strptime(row[0], '%Y-%m-%d') >= datetime.now().date()
    return False

@app.route('/')
def index():
    return render_template_string(open('templates/index.html').read())

@app.route('/admin/create_key')
def create_key():
    if request.environ.get('HTTP_X_VERCEL_FORWARDING', '') == '':
        new_key = secrets.token_hex(8)
        expiry = datetime.now() + timedelta(days=2)
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO api_keys (key, expiry) VALUES (?,?)", (new_key, expiry.date()))
        conn.commit()
        conn.close()
        return f'API Key mới: {new_key}, hết hạn: {expiry.date()}'
    return "OK"

@app.route('/admin/create_vip')
def create_vip():
    new_key = secrets.token_hex(12)
    expiry = datetime.now() + timedelta(days=365)
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO api_keys (key, expiry) VALUES (?,?)", (new_key, expiry.date()))
    conn.commit()
    conn.close()
    return f'KEY VIP: {new_key} – Hết hạn: {expiry.date()}'

@app.route('/api')
def api():
    key = request.args.get('apikey')
    link = request.args.get('link')
    mode = request.args.get('mode', 'nowm')
    if not key or not link or not check_key(key):
        return jsonify({'error': 'API Key không hợp lệ hoặc đã hết hạn!'})

    import requests
    try:
        r = requests.post("https://www.tikwm.com/api/", data={"url": link, "hd": 1})
        data = r.json().get("data", {})
        if mode == "hd":
            url = data.get("hdplay")
        elif mode == "music": url = data.get("music")
        else: url = data.get("play")
        return jsonify({'download': url or data.get("play")})
    except:
        return jsonify({'error': 'Lỗi xử lý video TikTok'})

# Export cho Vercel
handler = app