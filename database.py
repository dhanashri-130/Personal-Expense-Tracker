
import sqlite3
import os

# Create data folder if it does not exist
os.makedirs("data", exist_ok=True)

# Function to connect to database
def connect_db():
 conn = sqlite3.connect("data/expenses.db")
 return conn

# Function to create transactions table
def create_table():

    conn = connect_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            date TEXT NOT NULL,

            type TEXT NOT NULL,

            category TEXT NOT NULL,

            description TEXT,

            amount REAL NOT NULL

        )
    """)

    conn.commit()

    conn.close()

# Function to add a transaction
def add_transaction(date, type, category, description, amount):

    conn = connect_db()

    conn.execute("""
        INSERT INTO transactions
        (date, type, category, description, amount)

        VALUES (?, ?, ?, ?, ?)
    """, (date, type, category, description, amount))

    conn.commit()

    conn.close()

# Function to get all transactions
def get_transactions():

    conn = connect_db()

    cursor = conn.execute("""
        SELECT * FROM transactions
        ORDER BY date DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data

# Function to delete a transaction
def delete_transaction(transaction_id):

    conn = connect_db()

    conn.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    conn.commit()

    conn.close()


# Function to update a transaction
def update_transaction(transaction_id, date, type, category, description, amount):

    conn = connect_db()

    conn.execute("""
        UPDATE transactions

        SET date = ?,
            type = ?,
            category = ?,
            description = ?,
            amount = ?

        WHERE id = ?
    """, (date, type, category, description, amount, transaction_id))

    conn.commit()

    conn.close()
def create_budget_table():
    conn = connect_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT UNIQUE NOT NULL,
            amount REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()
def set_budget(month, amount):
    conn = connect_db()

    conn.execute("""
        INSERT OR REPLACE INTO budgets (month, amount)
        VALUES (?, ?)
    """, (month, amount))

    conn.commit()
    conn.close()


def get_budget(month):
    conn = connect_db()

    cursor = conn.execute(
        "SELECT amount FROM budgets WHERE month = ?",
        (month,)
    )

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else 0