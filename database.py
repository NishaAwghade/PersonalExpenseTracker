
import sqlite3
import pandas as pd

DATABASE = "expenses.db"


def get_connection():
    return sqlite3.connect(DATABASE)


def create_table():
    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month TEXT NOT NULL UNIQUE,
                amount REAL NOT NULL
            )
        """)


def add_transaction(transaction_type, amount, category, date, description):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO transactions
            (type, amount, category, date, description)
            VALUES (?, ?, ?, ?, ?)
        """, (transaction_type, amount, category, str(date), description))


def get_transactions():
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM transactions ORDER BY date DESC, id DESC",
            conn
        )


def delete_transaction(transaction_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM transactions WHERE id = ?",
            (transaction_id,)
        )


def update_transaction(transaction_id, transaction_type, amount,
                       category, date, description):
    with get_connection() as conn:
        conn.execute("""
            UPDATE transactions
            SET type = ?, amount = ?, category = ?,
                date = ?, description = ?
            WHERE id = ?
        """, (
            transaction_type, amount, category,
            str(date), description, transaction_id
        ))


def set_budget(month, amount):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO budgets (month, amount)
            VALUES (?, ?)
            ON CONFLICT(month)
            DO UPDATE SET amount = excluded.amount
        """, (month, amount))


def get_budget(month):
    with get_connection() as conn:
        result = conn.execute(
            "SELECT amount FROM budgets WHERE month = ?",
            (month,)
        ).fetchone()

    return result[0] if result else 0
