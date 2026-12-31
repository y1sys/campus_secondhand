from db.db_connection import DBConnection

class MessageDao:
    def __init__(self):
        self.db = DBConnection()

    def insert(self, message):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO message (itemId, userId, content, leaveTime) VALUES (?, ?, ?, ?)',
            (message.itemId, message.userId, message.content, message.leaveTime)
        )
        conn.commit()
        return cursor.lastrowid

    def find_by_item_id(self, itemId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT m.*, u.userName, u.studentId
            FROM message m
            JOIN user u ON m.userId = u.userId
            WHERE m.itemId = ?
            ORDER BY m.leaveTime DESC
        ''', (itemId,))
        return [dict(row) for row in cursor.fetchall()]

    def delete_by_item_id(self, itemId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM message WHERE itemId = ?', (itemId,))
        conn.commit()
        return cursor.rowcount > 0
