# models/user.py
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db_connection
from flask_login import UserMixin

class User(UserMixin):
    def __init__(self, id, username, password, first_name, last_name, middle_name=None):
        self.id = id
        self.username = username
        self.password = password
        self.first_name = first_name
        self.last_name = last_name
        self.middle_name = middle_name

    @staticmethod
    def get_by_id(user_id):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        
        if user:
            return User(
                user['id'],
                user['username'],
                user['password'],
                user['first_name'],
                user['last_name'],
                user.get('middle_name')
            )
        return None

    @staticmethod
    def authenticate(username, password):
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            return User(
                user['id'],
                user['username'],
                user['password'],
                user['first_name'],
                user['last_name'],
                user.get('middle_name')
            )
        return None

    @staticmethod
    def create(username, password, first_name, last_name, middle_name=None):
        hashed_password = generate_password_hash(password)
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO users (username, password, first_name, last_name, middle_name) VALUES (%s, %s, %s, %s, %s)",
                (username, hashed_password, first_name, last_name, middle_name)
            )
            conn.commit()
            success = True
        except Exception as e:
            print(f"Ошибка: {e}")
            success = False
        finally:
            cur.close()
            conn.close()
        return success