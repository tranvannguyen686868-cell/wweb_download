import sqlite3
import os

DB_PATH = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not os.path.exists(DB_PATH):
        conn = get_db_connection()
        # Create APKs table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS apks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                version TEXT NOT NULL,
                gdrive_link TEXT NOT NULL,
                notification TEXT,
                date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Create Admin table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS admin (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        ''')
        # Insert default admin (username: admin, password: admin123 - plain for now, will fix later)
        # Note: In a real app, use Werkzeug security to hash passwords.
        conn.execute('INSERT OR IGNORE INTO admin (username, password_hash) VALUES (?, ?)', ('admin', 'admin123'))
        conn.commit()
        conn.close()

if __name__ == '__main__':
    init_db()
