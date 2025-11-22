from flask import Blueprint, jsonify, render_template
import secrets, sqlite3
from datetime import datetime, timedelta
import config

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin')
def admin_dashboard():
    return render_template('admin.html')

# Tạo key MIỄN PHÍ – chỉ 2 ngày (dùng cho người dùng)
@admin_bp.route('/admin/create_key')
def create_key():
    new_key = secrets.token_hex(8)
    expiry = datetime.now() + timedelta(days=2)
    conn = sqlite3.connect(config.DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO api_keys (key, expiry) VALUES (?,?)", (new_key, expiry.date()))
    conn.commit()
    conn.close()
    return f'API Key mới: {new_key}, hết hạn: {expiry.date()}'

# Tạo key VIP 365 ngày – bạn dùng để bán
@admin_bp.route('/admin/create_vip')
def create_vip():
    new_key = secrets.token_hex(12)
    expiry = datetime.now() + timedelta(days=365)
    conn = sqlite3.connect(config.DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO api_keys (key, expiry) VALUES (?,?)", (new_key, expiry.date()))
    conn.commit()
    conn.close()
    return f'KEY VIP: {new_key} – Hiệu lực đến {expiry.date()} (1 năm)'

@admin_bp.route('/admin/list_keys_json')
def list_keys_json():
    conn = sqlite3.connect(config.DB_FILE)
    c = conn.cursor()
    c.execute("SELECT key, expiry FROM api_keys ORDER BY expiry DESC")
    rows = c.fetchall()
    conn.close()
    return jsonify([{'key':k,'expiry':exp} for k,exp in rows])

@admin_bp.route('/admin/stats_json')
def stats_json():
    conn = sqlite3.connect(config.DB_FILE)
    c = conn.cursor()
    c.execute("SELECT link, count, last_download FROM downloads ORDER BY count DESC LIMIT 50")
    rows = c.fetchall()
    conn.close()
    return jsonify([{'link':l,'count':c,'last_download':ld} for l,c,ld in rows])

@admin_bp.route('/admin/delete_key/<key>')
def delete_key(key):
    conn = sqlite3.connect(config.DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM api_keys WHERE key=?", (key,))
    conn.commit()
    conn.close()
    return 'Đã xóa key'

@admin_bp.route('/admin/reset_count', methods=['POST'])
def reset_count():
    data = request.get_json()
    link = data.get('link')
    conn = sqlite3.connect(config.DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE downloads SET count=0, last_download=NULL WHERE link=?", (link,))
    conn.commit()
    conn.close()
    return 'Reset OK'