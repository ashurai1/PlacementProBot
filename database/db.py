import sqlite3
import logging

logger = logging.getLogger(__name__)

def init_db():
    try:
        conn = sqlite3.connect('bot_data.db')
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                usage_count INTEGER DEFAULT 0
            )
        ''')
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Error initializing database: {e}")

def track_usage(user_id: int):
    try:
        conn = sqlite3.connect('bot_data.db')
        c = conn.cursor()
        c.execute('SELECT usage_count FROM users WHERE user_id = ?', (user_id,))
        row = c.fetchone()
        if row:
            c.execute('UPDATE users SET usage_count = usage_count + 1 WHERE user_id = ?', (user_id,))
        else:
            c.execute('INSERT INTO users (user_id, usage_count) VALUES (?, 1)', (user_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Database error: {e}")
