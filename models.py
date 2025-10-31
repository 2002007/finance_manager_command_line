
from db import get_connection
from datetime import datetime
from collections import defaultdict

def add_transaction(user_id: int, ttype: str, amount: float, category: str, note: str='', date: str=None):
    if date is None:
        date = datetime.utcnow().strftime('%Y-%m-%d')
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('INSERT INTO transactions (user_id, type, amount, category, note, date) VALUES (?,?,?,?,?,?)',
                (user_id, ttype, amount, category, note, date))
    conn.commit()
    conn.close()

def update_transaction(tx_id: int, user_id: int, **fields):
    allowed = {'type','amount','category','note','date'}
    sets = []
    vals = []
    for k,v in fields.items():
        if k in allowed:
            sets.append(f"{k} = ?")
            vals.append(v)
    if not sets:
        return False
    vals.append(tx_id)
    vals.append(user_id)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"UPDATE transactions SET {', '.join(sets)} WHERE id = ? AND user_id = ?", vals)
    conn.commit()
    ok = cur.rowcount > 0
    conn.close()
    return ok

def delete_transaction(tx_id: int, user_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('DELETE FROM transactions WHERE id = ? AND user_id = ?', (tx_id, user_id))
    conn.commit()
    ok = cur.rowcount > 0
    conn.close()
    return ok

def list_transactions(user_id: int, month: str=None):
    conn = get_connection()
    cur = conn.cursor()
    if month:
        like = month + '%'
        cur.execute('SELECT * FROM transactions WHERE user_id = ? AND date LIKE ? ORDER BY date DESC', (user_id, like))
    else:
        cur.execute('SELECT * FROM transactions WHERE user_id = ? ORDER BY date DESC', (user_id,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def set_budget(user_id: int, category: str, month: str, amount: float):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('INSERT OR REPLACE INTO budgets (user_id, category, month, amount) VALUES (?,?,?,?)',
                (user_id, category, month, amount))
    conn.commit()
    conn.close()

def get_budgets(user_id: int, month: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM budgets WHERE user_id = ? AND month = ?', (user_id, month))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def _sum_by_type_and_category(user_id: int, month_like: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('SELECT type, category, SUM(amount) as total FROM transactions WHERE user_id = ? AND date LIKE ? GROUP BY type, category', (user_id, month_like))
    rows = cur.fetchall()
    conn.close()
    return rows

def monthly_report(user_id: int, month: str):
    # month format: YYYY-MM
    like = month + '%'
    rows = _sum_by_type_and_category(user_id, like)
    income = 0.0
    expenses = 0.0
    by_category = {}
    for r in rows:
        ttype = r['type']
        cat = r['category']
        total = r['total'] or 0.0
        by_category.setdefault(cat, {'income':0.0,'expense':0.0})
        if ttype == 'income':
            income += total
            by_category[cat]['income'] = total
        else:
            expenses += total
            by_category[cat]['expense'] = total
    savings = income - expenses
    return {'month': month, 'income': income, 'expenses': expenses, 'savings': savings, 'by_category': by_category}

def yearly_report(user_id: int, year: str):
    # year format: YYYY
    like = year + '%'
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('SELECT type, SUM(amount) as total FROM transactions WHERE user_id = ? AND date LIKE ? GROUP BY type', (user_id, like))
    rows = cur.fetchall()
    conn.close()
    income = 0.0
    expenses = 0.0
    for r in rows:
        if r['type'] == 'income':
            income = r['total'] or 0.0
        else:
            expenses = r['total'] or 0.0
    savings = income - expenses
    return {'year': year, 'income': income, 'expenses': expenses, 'savings': savings}
