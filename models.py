from database import get_connection

def get_all_currencies(exclude_rub=False):
    conn = get_connection()
    query = "SELECT id, code, name FROM currencies"
    if exclude_rub:
        query += " WHERE code != 'RUB'"
    cur = conn.execute(query)
    rows = cur.fetchall()
    conn.close()
    return rows

def get_rate(currency_id, date):
    conn = get_connection()
    cur = conn.execute(
        "SELECT buy, sell FROM rates WHERE currency_id=? AND date=? ORDER BY id DESC LIMIT 1",
        (currency_id, date)
    )
    row = cur.fetchone()
    conn.close()
    return row

def set_rate(currency_id, date, buy, sell):
    conn = get_connection()
    conn.execute("DELETE FROM rates WHERE currency_id=? AND date=?", (currency_id, date))
    conn.execute("INSERT INTO rates (currency_id, date, buy, sell) VALUES (?,?,?,?)",
                 (currency_id, date, buy, sell))
    conn.commit()
    conn.close()

def get_balance(currency_id):
    conn = get_connection()
    cur = conn.execute("SELECT balance FROM cash_balance WHERE currency_id=?", (currency_id,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else 0.0

def update_balance(currency_id, delta):
    conn = get_connection()
    conn.execute("UPDATE cash_balance SET balance = balance + ? WHERE currency_id=?", (delta, currency_id))
    conn.commit()
    conn.close()

def add_operation(op_type, currency_from, currency_to, amount, amount_result, rate, user_id):
    conn = get_connection()
    conn.execute('''INSERT INTO operations (type, currency_from_id, currency_to_id, amount, amount_result, rate, user_id)
                    VALUES (?,?,?,?,?,?,?)''',
                 (op_type, currency_from, currency_to, amount, amount_result, rate, user_id))
    conn.commit()
    conn.close()

def get_operations(start_date=None, end_date=None):
    conn = get_connection()
    query = '''SELECT o.id, o.type, c1.code, c2.code, o.amount, o.amount_result, o.rate,
                      u.username, o.timestamp
               FROM operations o
               JOIN currencies c1 ON o.currency_from_id = c1.id
               JOIN currencies c2 ON o.currency_to_id = c2.id
               JOIN users u ON o.user_id = u.id'''
    params = []
    if start_date and end_date:
        query += " WHERE o.timestamp BETWEEN ? AND ?"
        params = [start_date, end_date]
    query += " ORDER BY o.timestamp DESC"
    cur = conn.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return rows

def get_users():
    conn = get_connection()
    cur = conn.execute("SELECT id, username, role FROM users")
    rows = cur.fetchall()
    conn.close()
    return rows

def add_user(username, password_hash, role):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO users (username, password_hash, role) VALUES (?,?,?)",
                     (username, password_hash, role))
        conn.commit()
        conn.close()
        return True
    except:
        return False

def update_user_role(user_id, new_role):
    conn = get_connection()
    conn.execute("UPDATE users SET role=? WHERE id=?", (new_role, user_id))
    conn.commit()
    conn.close()

def delete_user(user_id):
    conn = get_connection()
    conn.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()