import sqlite3
from datetime import date

DB = "complaints.db"
STATUSES = ["Draft", "Submitted", "Resolved"]

def run(query, params=()):
    con = sqlite3.connect(DB)
    with con:
        rows = con.execute(query, params).fetchall()
    con.close()
    return rows

run("""CREATE TABLE IF NOT EXISTS complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created TEXT, draft TEXT, status TEXT)""")

columns = [row[1] for row in run("PRAGMA table_info(complaints)")]
if "portal_no" not in columns:
    run("ALTER TABLE complaints ADD COLUMN portal_no TEXT DEFAULT ''")
if "photo" not in columns:
    run("ALTER TABLE complaints ADD COLUMN photo BLOB")

def save_complaint(draft):
    run("INSERT INTO complaints (created, draft, status) VALUES (?, ?, ?)",
        (date.today().isoformat(), draft, "Draft"))

def get_complaints():
    return run("SELECT id, created, draft, status FROM complaints ORDER BY id DESC")

def update_status(complaint_id, status):
    run("UPDATE complaints SET status = ? WHERE id = ?", (status, complaint_id))

def get_portal_no(complaint_id):
    return run("SELECT portal_no FROM complaints WHERE id = ?", (complaint_id,))[0][0]

def save_portal_no(complaint_id, portal_no):
    run("UPDATE complaints SET portal_no = ? WHERE id = ?", (portal_no, complaint_id))

def save_photo(photo):
    run("UPDATE complaints SET photo = ? WHERE id = (SELECT MAX(id) FROM complaints)", (photo,))

def get_photo(complaint_id):
    return run("SELECT photo FROM complaints WHERE id = ?", (complaint_id,))[0][0]
existing = [row[1] for row in run("PRAGMA table_info(complaints)")]
if "lat" not in existing:
    run("ALTER TABLE complaints ADD COLUMN lat REAL")
    run("ALTER TABLE complaints ADD COLUMN lon REAL")

def save_coords(lat, lon):
    run("UPDATE complaints SET lat = ?, lon = ? WHERE id = (SELECT MAX(id) FROM complaints)", (lat, lon))

def get_all_coords():
    return run("SELECT lat, lon FROM complaints WHERE lat IS NOT NULL AND lon IS NOT NULL")