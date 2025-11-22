import sqlite3
from datetime import datetime
import config

def init_db():
    conn = sqlite3.connect(config.DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS api_keys (
                    key TEXT PRIMARY KEY,
                    expiry DATE
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS downloads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    link TEXT,
                    count INTEGER DEFAULT 0,
                    last_download DATE
                )''')
    conn.commit()
    conn.close()

def check_api_key(key):
    conn = sqlite3.connect(config.DB_FILE)
    c = conn.cursor()
    c.execute("SELECT expiry FROM api_keys WHERE key=?", (key,))
    row = c.fetchone()
    conn.close()
    if row:
        expiry = datetime.strptime(row[0], '%Y-%m-%d')
        return expiry >= datetime.now()
    return False

def update_download(link):
    conn = sqlite3.connect(config.DB_FILE)
    c = conn.cursor()
    c.execute("SELECT count FROM downloads WHERE link=?", (link,))
    row = c.fetchone()
    if row:
        c.execute("UPDATE downloads SET count=count+1, last_download=? WHERE link=?", (datetime.now().date(), link))
    else:
        c.execute("INSERT INTO downloads (link, count, last_download) VALUES (?,1,?)", (link, datetime.now().date()))
    conn.commit()
    conn.close()