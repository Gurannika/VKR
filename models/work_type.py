# models/work_type.py
from db import get_db_connection

class WorkType:
    @staticmethod
    def get_all_for_user(user_id):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT * FROM work_types WHERE is_default = TRUE OR user_id = %s ORDER BY is_default DESC, name",
            (user_id,)
        )
        work_types = cur.fetchall()
        cur.close()
        conn.close()
        return work_types

    @staticmethod
    def create(user_id, name):
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO work_types (user_id, name, is_default) VALUES (%s, %s, FALSE)",
                (user_id, name)
            )
            conn.commit()
            work_type_id = cur.lastrowid
            cur.close()
            conn.close()
            return work_type_id
        except Exception as e:
            cur.close()
            conn.close()
            raise e

    @staticmethod
    def get_by_id(work_type_id):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM work_types WHERE id = %s", (work_type_id,))
        work_type = cur.fetchone()
        cur.close()
        conn.close()
        return work_type