
import sqlite3

DB_NAME = "garments.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS garments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            size TEXT NOT NULL,
            color TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            garment_id INTEGER NOT NULL,
            garment_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total_price REAL NOT NULL,
            sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (garment_id) REFERENCES garments(id)
        )
    """)

    conn.commit()
    conn.close()


def add_garment(name, category, size, color, price, quantity):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO garments
        (name, category, size, color, price, quantity)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, category, size, color, price, quantity))

    conn.commit()
    conn.close()


def get_garments():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM garments ORDER BY id DESC")

    data = cursor.fetchall()

    conn.close()

    return data


def update_garment(garment_id, name, category, size, color, price, quantity):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE garments
        SET name = ?, category = ?, size = ?,
            color = ?, price = ?, quantity = ?
        WHERE id = ?
    """, (name, category, size, color, price, quantity, garment_id))

    conn.commit()
    conn.close()


def delete_garment(garment_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM garments WHERE id = ?",
        (garment_id,)
    )

    conn.commit()
    conn.close()


def add_sale(garment_id, garment_name, quantity, total_price):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute("""
            UPDATE garments
            SET quantity = quantity - ?
            WHERE id = ? AND quantity >= ?
        """, (quantity, garment_id, quantity))

        if cursor.rowcount == 0:
            conn.rollback()
            return False

        cursor.execute("""
            INSERT INTO sales
            (garment_id, garment_name, quantity, total_price)
            VALUES (?, ?, ?, ?)
        """, (garment_id, garment_name, quantity, total_price))

        conn.commit()

        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_sales():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM sales ORDER BY id DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data
