from db.db_connection import DBConnection

class CategoryDao:
    def __init__(self):
        self.db = DBConnection()

    def insert(self, category):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO category (categoryName, description) VALUES (?, ?)',
            (category.categoryName, category.description)
        )
        conn.commit()
        return cursor.lastrowid

    def find_all(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM category ORDER BY categoryId')
        return [dict(row) for row in cursor.fetchall()]

    def find_by_id(self, categoryId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM category WHERE categoryId = ?', (categoryId,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update(self, category):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE category SET categoryName=?, description=? WHERE categoryId=?',
            (category.categoryName, category.description, category.categoryId)
        )
        conn.commit()
        return cursor.rowcount > 0

    def delete(self, categoryId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM category WHERE categoryId = ?', (categoryId,))
        conn.commit()
        return cursor.rowcount > 0

    def count_items(self, categoryId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as cnt FROM item WHERE categoryId = ?', (categoryId,))
        return cursor.fetchone()['cnt']
