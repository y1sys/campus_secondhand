from db.db_connection import DBConnection

class UserDao:
    def __init__(self):
        self.db = DBConnection()

    def insert(self, user):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO user (studentId, userName, password, contact, role, status) VALUES (?, ?, ?, ?, ?, ?)',
            (user.studentId, user.userName, user.password, user.contact, user.role, user.status)
        )
        conn.commit()
        return cursor.lastrowid

    def find_by_student_id(self, studentId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM user WHERE studentId = ?', (studentId,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def find_by_id(self, userId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM user WHERE userId = ?', (userId,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def find_all(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM user ORDER BY userId DESC')
        return [dict(row) for row in cursor.fetchall()]

    def update(self, user):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE user SET userName=?, password=?, contact=?, role=?, status=? WHERE userId=?',
            (user.userName, user.password, user.contact, user.role, user.status, user.userId)
        )
        conn.commit()
        return cursor.rowcount > 0

    def update_status(self, userId, status):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE user SET status=? WHERE userId=?', (status, userId))
        conn.commit()
        return cursor.rowcount > 0

    def count(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as cnt FROM user')
        return cursor.fetchone()['cnt']
