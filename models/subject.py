# models/subject.py
from db import get_db_connection

class Subject:
    @staticmethod
    def get_all_for_user(user_id):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM subjects WHERE user_id = %s ORDER BY name", (user_id,))
        subjects = cur.fetchall()
        cur.close()
        conn.close()
        return subjects

    @staticmethod
    def create(user_id, name, description=None, color='#3498db'):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO subjects (user_id, name, description, color) VALUES (%s, %s, %s, %s)",
            (user_id, name, description, color)
        )
        conn.commit()
        subject_id = cur.lastrowid
        cur.close()
        conn.close()
        return subject_id

    @staticmethod
    def get_by_id(subject_id):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM subjects WHERE id = %s", (subject_id,))
        subject = cur.fetchone()
        cur.close()
        conn.close()
        return subject

    @staticmethod
    def update(subject_id, name, description=None, color='#3498db'):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE subjects SET name = %s, description = %s, color = %s WHERE id = %s",
            (name, description, color, subject_id)
        )
        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def delete(subject_id):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM subjects WHERE id = %s", (subject_id,))
        conn.commit()
        cur.close()
        conn.close()