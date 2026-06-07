# models/event.py
from db import get_db_connection

class Event:
    @staticmethod
    def get_all_for_user(user_id):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM events WHERE user_id = %s ORDER BY event_date", (user_id,))
        events = cur.fetchall()
        cur.close()
        conn.close()
        return events

    @staticmethod
    def create(user_id, title, event_date, description=None, color='#e74c3c'):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO events (user_id, title, description, event_date, color) VALUES (%s, %s, %s, %s, %s)",
            (user_id, title, description, event_date, color)
        )
        conn.commit()
        event_id = cur.lastrowid
        cur.close()
        conn.close()
        return event_id

    @staticmethod
    def get_by_id(event_id):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM events WHERE id = %s", (event_id,))
        event = cur.fetchone()
        cur.close()
        conn.close()
        return event

    @staticmethod
    def update(event_id, title, event_date, description=None, color='#e74c3c'):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE events SET title = %s, description = %s, event_date = %s, color = %s WHERE id = %s",
            (title, description, event_date, color, event_id)
        )
        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def delete(event_id):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM events WHERE id = %s", (event_id,))
        conn.commit()
        cur.close()
        conn.close()