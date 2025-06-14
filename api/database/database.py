import psycopg2
from ..config import *
from datetime import datetime
import secrets


class SQLDatabase:
    def __init__(self):
        conn = psycopg2.connect(database=DATABASE, host=HOST, port=PORT, user=USER, password=PASSWORD)
        self.cur = conn.cursor()
        conn.set_session(autocommit=True)

    # Add message after each question and answer
    def insert_chat(self, conversation_id, sender, message_text):
        query = "INSERT INTO chat_history (conversation_id, sender, message) VALUES (%s, %s, %s)"
        self.cur.execute(query, (conversation_id, sender, message_text))

    # Get user_id from username (unique)
    def get_userid_from_username(self, username):
        self.cur.execute(f"SELECT id FROM users WHERE username=%s", (username,))
        return self.cur.fetchall()[0][0]
    
    # Get conversation sessions with system based on userid
    def get_conversation_session_system(self, user_id):
        self.cur.execute(
            "SELECT id, name FROM conversations WHERE user_id=%s AND is_user_data=FALSE",
            (user_id,)
        )
        return self.cur.fetchall()
    
    # Get conversation sessions with user data based on userid
    def get_conversation_session_user(self, user_id):
        self.cur.execute(
            "SELECT id, name FROM conversations WHERE user_id=%s AND is_user_data=TRUE",
            (user_id,)
        )
        return self.cur.fetchall()

    # Create a new conversation
    def create_conversation(self, conversation_name, user_id, is_user_data):
        query = """
            INSERT INTO conversations (name, user_id, is_user_data)
            VALUES (%s, %s, %s)
            RETURNING id
        """
        self.cur.execute(query, (conversation_name, user_id, is_user_data))
        return self.cur.fetchone()[0]

    # Get user_id corresponding to the input conversation_id
    def get_userid_from_cid(self, conversation_id):
        self.cur.execute("SELECT user_id FROM conversations WHERE id=%s", (conversation_id,))
        return self.cur.fetchone()[0]

    # Get chat history from each conversation_id: 8 chat history = 4 conversations
    def get_chat_history(self, conversation_id):
        self.cur.execute(
            "SELECT sender, message FROM chat_history WHERE conversation_id=%s ORDER BY timestamp",
            (conversation_id,)
        )
        return self.cur.fetchall()[-8::]
    
    # Get user password for login
    def get_password_of_user(self, name):
        self.cur.execute("SELECT password FROM users WHERE username=%s", (name,))
        result = self.cur.fetchone()
        return result[0] if result else None

    # Register account
    def register_account(self, name, password):
        try:
            self.cur.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s)",
                (name, password)
            )
            print("Register account successfully!")
            return True
        except psycopg2.IntegrityError:
            print(f"The name {name} already exists!")
            return False

    # Save user's file information to files table
    def get_total_size(self, user_id):
        self.cur.execute("SELECT SUM(file_size) FROM files WHERE user_id=%s", (user_id,))
        total_size = self.cur.fetchone()[0]
        return total_size or 0

    def save_file_detail(self, file_name, file_size, user_id):
        total_size = self.get_total_size(user_id)
        if total_size < 50 and file_size < 20:
            self.cur.execute(
                "INSERT INTO files (filename, file_size, user_id) VALUES (%s, %s, %s)",
                (file_name, file_size, user_id)
            )
            return 1
        return 0

    # Get user's files
    def get_files(self, user_id):
        self.cur.execute(
            "SELECT filename, file_size FROM files WHERE user_id=%s",
            (user_id,)
        )
        return self.cur.fetchall()

    # Delete user's file information from files
    def delete_file(self, file_name, user_id):
        self.cur.execute(
            "DELETE FROM files WHERE filename=%s AND user_id=%s",
            (file_name, user_id)
        )

    # Delete conversation
    def delete_conversation(self, conversation_id):
        self.cur.execute("DELETE FROM chat_history WHERE conversation_id=%s", (conversation_id,))
        self.cur.execute("DELETE FROM conversations WHERE id=%s", (conversation_id,))

