from db.db_connection import DBConnection

class FavoriteDao:
    def __init__(self):
        self.db = DBConnection()

    def insert(self, favorite):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO favorite (userId, itemId, addTime) VALUES (?, ?, ?)',
            (favorite.userId, favorite.itemId, favorite.addTime)
        )
        conn.commit()
        return cursor.lastrowid

    def delete(self, favoriteId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM favorite WHERE favoriteId = ?', (favoriteId,))
        conn.commit()
        return cursor.rowcount > 0

    def delete_by_user_item(self, userId, itemId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM favorite WHERE userId = ? AND itemId = ?', (userId, itemId))
        conn.commit()
        return cursor.rowcount > 0

    def find_by_user_id(self, userId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT f.*, i.title, i.price, i.condition, i.imagePath, i.status
            FROM favorite f
            JOIN item i ON f.itemId = i.itemId
            WHERE f.userId = ?
            ORDER BY f.addTime DESC
        ''', (userId,))
        return [dict(row) for row in cursor.fetchall()]

    def exists(self, userId, itemId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT favoriteId FROM favorite WHERE userId = ? AND itemId = ?', (userId, itemId))
        return cursor.fetchone() is not None
