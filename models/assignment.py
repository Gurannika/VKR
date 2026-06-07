# models/assignment.py
from db import get_db_connection

class Assignment:
    @staticmethod
    def get_all_for_user(user_id):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT a.*, s.name as subject_name, s.color as subject_color, 
                   w.name as work_type_name
            FROM assignments a
            JOIN subjects s ON a.subject_id = s.id
            JOIN work_types w ON a.work_type_id = w.id
            WHERE a.user_id = %s
            ORDER BY a.start_date, a.end_date
        """, (user_id,))
        assignments = cur.fetchall()
        cur.close()
        conn.close()
        return assignments

    @staticmethod
    def create(user_id, subject_id, work_type_id, title, start_date, end_date, description=None, status='planned'):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO assignments (user_id, subject_id, work_type_id, title, description, start_date, end_date, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (user_id, subject_id, work_type_id, title, description, start_date, end_date, status))
        conn.commit()
        assignment_id = cur.lastrowid
        cur.close()
        conn.close()
        return assignment_id

    @staticmethod
    def get_by_id(assignment_id):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT a.*, s.name as subject_name, w.name as work_type_name
            FROM assignments a
            JOIN subjects s ON a.subject_id = s.id
            JOIN work_types w ON a.work_type_id = w.id
            WHERE a.id = %s
        """, (assignment_id,))
        assignment = cur.fetchone()
        cur.close()
        conn.close()
        return assignment

    @staticmethod
    def update(assignment_id, subject_id, work_type_id, title, start_date, end_date, description=None, status='planned'):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE assignments 
            SET subject_id = %s, work_type_id = %s, title = %s, description = %s, 
                start_date = %s, end_date = %s, status = %s
            WHERE id = %s
        """, (subject_id, work_type_id, title, description, start_date, end_date, status, assignment_id))
        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def delete(assignment_id):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM assignments WHERE id = %s", (assignment_id,))
        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def get_workload_alerts(user_id):
        """
        Анализ распределения ресурсов (поиск перегруженных дней).
        Возвращает дни, на которые выпадает 2 и более невыполненных дедлайнов.
        """
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT end_date, 
                   COUNT(*) as task_count, 
                   GROUP_CONCAT(title SEPARATOR ', ') as overlapping_tasks
            FROM assignments
            WHERE user_id = %s 
              AND status != 'completed' 
              AND end_date >= CURDATE()
            GROUP BY end_date
            HAVING task_count >= 2
            ORDER BY end_date ASC
        """, (user_id,))
        alerts = cur.fetchall()
        cur.close()
        conn.close()
        return alerts