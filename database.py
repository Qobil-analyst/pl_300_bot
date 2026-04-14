import sqlite3

DB_NAME = 'bot.db'

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            active INTEGER DEFAULT 1
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS user_history (
            user_id INTEGER,
            question_id INTEGER,
            PRIMARY KEY (user_id, question_id)
        )
    ''')
    conn.commit()
    conn.close()

def add_user(user_id, username):
    conn = get_connection()
    c = conn.cursor()
    c.execute('INSERT OR IGNORE INTO users (user_id, username, active) VALUES (?, ?, 1)', (user_id, username))
    conn.commit()
    conn.close()

def get_all_active_users():
    conn = get_connection()
    c = conn.cursor()
    c.execute('SELECT user_id FROM users WHERE active = 1')
    users = [row[0] for row in c.fetchall()]
    conn.close()
    return users

def get_user_history(user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute('SELECT question_id FROM user_history WHERE user_id = ?', (user_id,))
    history = [row[0] for row in c.fetchall()]
    conn.close()
    return history

def add_to_history(user_id, question_ids):
    if not question_ids:
        return
    conn = get_connection()
    c = conn.cursor()
    for qid in question_ids:
        c.execute('INSERT OR IGNORE INTO user_history (user_id, question_id) VALUES (?, ?)', (user_id, qid))
    conn.commit()
    conn.close()
