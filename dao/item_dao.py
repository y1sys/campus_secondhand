from db.db_connection import DBConnection

class ItemDao:
    def __init__(self):
        self.db = DBConnection()

    def insert(self, item):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO item (title, price, condition, description, imagePath, status, publishTime, ownerId, categoryId)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (item.title, item.price, item.condition, item.description,
             item.imagePath, item.status, item.publishTime, item.ownerId, item.categoryId)
        )
        conn.commit()
        return cursor.lastrowid

    def find_by_id(self, itemId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM item WHERE itemId = ?', (itemId,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def find_all(self, status=None):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        if status:
            cursor.execute('SELECT * FROM item WHERE status = ? ORDER BY publishTime DESC', (status,))
        else:
            cursor.execute('SELECT * FROM item ORDER BY publishTime DESC')
        return [dict(row) for row in cursor.fetchall()]

    def search_by_criteria(self, keyword='', categoryId=None, sortOrder='最新发布', status='在售'):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        sql = 'SELECT * FROM item WHERE status = ?'
        params = [status]
        if keyword:
            sql += ' AND (title LIKE ? OR description LIKE ?)'
            params.extend([f'%{keyword}%', f'%{keyword}%'])
        if categoryId is not None and categoryId != 0:
            sql += ' AND categoryId = ?'
            params.append(categoryId)

        if sortOrder == '价格升序':
            sql += ' ORDER BY price ASC'
        elif sortOrder == '价格降序':
            sql += ' ORDER BY price DESC'
        else:
            sql += ' ORDER BY publishTime DESC'

        cursor.execute(sql, params)
        return [dict(row) for row in cursor.fetchall()]

    def find_by_owner(self, ownerId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM item WHERE ownerId = ? ORDER BY publishTime DESC', (ownerId,))
        return [dict(row) for row in cursor.fetchall()]

    def update(self, item):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''UPDATE item SET title=?, price=?, condition=?, description=?,
               imagePath=?, status=?, categoryId=? WHERE itemId=?''',
            (item.title, item.price, item.condition, item.description,
             item.imagePath, item.status, item.categoryId, item.itemId)
        )
        conn.commit()
        return cursor.rowcount > 0

    def delete(self, itemId):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM item WHERE itemId = ?', (itemId,))
        conn.commit()
        return cursor.rowcount > 0

    def update_status(self, itemId, status):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE item SET status=? WHERE itemId=?', (status, itemId))
        conn.commit()
        return cursor.rowcount > 0

    def count(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as cnt FROM item')
        return cursor.fetchone()['cnt']

    def count_by_category(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.categoryName, COUNT(i.itemId) as cnt
            FROM category c
            LEFT JOIN item i ON c.categoryId = i.categoryId AND i.status != '已删除'
            GROUP BY c.categoryId
        ''')
        return [dict(row) for row in cursor.fetchall()]
