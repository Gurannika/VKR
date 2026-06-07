# models/todo.py
from db import get_db_connection

class Todo:
    @staticmethod
    def get_all_for_user(user_id, filter_type='all'):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # ФОРМУЛА ПРИОРИТЕТА:
        # Важность (high=30, medium=20, low=10) минус количество дней до дедлайна.
        # Если дедлайна нет, считаем, что до него 30 дней.
        # Чем выше eisenhower_score, тем важнее и срочнее задача.
        base_query = """
            SELECT *,
                   DATEDIFF(due_date, CURDATE()) as days_left,
                   (CASE priority WHEN 'high' THEN 30 WHEN 'medium' THEN 20 WHEN 'low' THEN 10 ELSE 0 END) 
                   - IFNULL(DATEDIFF(due_date, CURDATE()), 30) as eisenhower_score
            FROM todos 
            WHERE user_id = %s
        """
        
        if filter_type == 'active':
            cur.execute(base_query + " AND completed = FALSE ORDER BY eisenhower_score DESC, created_at DESC", (user_id,))
        elif filter_type == 'completed':
            cur.execute(base_query + " AND completed = TRUE ORDER BY updated_at DESC", (user_id,))
        else:  # all
            cur.execute(base_query + " ORDER BY completed ASC, eisenhower_score DESC, created_at DESC", (user_id,))
        
        todos = cur.fetchall()
        cur.close()
        conn.close()
        return todos

    @staticmethod
    def create(user_id, title, description=None, priority='medium', due_date=None):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO todos (user_id, title, description, priority, due_date) VALUES (%s, %s, %s, %s, %s)",
            (user_id, title, description, priority, due_date)
        )
        conn.commit()
        todo_id = cur.lastrowid
        cur.close()
        conn.close()
        return todo_id

    @staticmethod
    def get_by_id(todo_id):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM todos WHERE id = %s", (todo_id,))
        todo = cur.fetchone()
        cur.close()
        conn.close()
        return todo

    @staticmethod
    def update(todo_id, title, description=None, priority='medium', due_date=None):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE todos SET title = %s, description = %s, priority = %s, due_date = %s WHERE id = %s",
            (title, description, priority, due_date, todo_id)
        )
        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def toggle_completed(todo_id):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE todos SET completed = NOT completed WHERE id = %s",
            (todo_id,)
        )
        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def delete(todo_id):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM todos WHERE id = %s", (todo_id,))
        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def get_stats(user_id):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        cur.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN completed = FALSE THEN 1 ELSE 0 END) as active,
                SUM(CASE WHEN completed = TRUE THEN 1 ELSE 0 END) as completed,
                SUM(CASE WHEN completed = FALSE AND due_date < CURDATE() THEN 1 ELSE 0 END) as overdue
            FROM todos 
            WHERE user_id = %s
        """, (user_id,))
        
        stats = cur.fetchone()
        cur.close()
        conn.close()
        return stats