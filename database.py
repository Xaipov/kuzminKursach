import sqlite3
import os

DB_NAME = 'exchange.db'

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS currencies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS rates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        currency_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        buy REAL NOT NULL,
        sell REAL NOT NULL,
        FOREIGN KEY (currency_id) REFERENCES currencies(id)
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin','cashier'))
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS operations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL CHECK(type IN ('buy','sell','conversion')),
        currency_from_id INTEGER NOT NULL,
        currency_to_id INTEGER NOT NULL,
        amount REAL NOT NULL,
        amount_result REAL NOT NULL,
        rate REAL NOT NULL,
        user_id INTEGER NOT NULL,
        timestamp TEXT DEFAULT (datetime('now','localtime')),
        FOREIGN KEY (currency_from_id) REFERENCES currencies(id),
        FOREIGN KEY (currency_to_id) REFERENCES currencies(id),
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS cash_balance (
        currency_id INTEGER PRIMARY KEY,
        balance REAL DEFAULT 0.0,
        FOREIGN KEY (currency_id) REFERENCES currencies(id)
    )''')
    # Добавим валюты по умолчанию, если таблица пуста
    cur.execute("SELECT COUNT(*) FROM currencies")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO currencies (code, name) VALUES ('RUB', 'Российский рубль')")
        cur.execute("INSERT INTO currencies (code, name) VALUES ('USD', 'Доллар США')")
        cur.execute("INSERT INTO currencies (code, name) VALUES ('EUR', 'Евро')")
        cur.execute("INSERT INTO currencies (code, name) VALUES ('GBP', 'Фунт стерлингов')")
        # Начальные остатки (для рубля не ограничен условно)
        for cid in range(1, 5):
            cur.execute("INSERT OR IGNORE INTO cash_balance (currency_id, balance) VALUES (?, 0)", (cid,))
    # Создаём админа по умолчанию, если пользователей нет
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        from utils import hash_password
        cur.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'admin')",
                    ('admin', hash_password('admin')))
    conn.commit()
    conn.close()