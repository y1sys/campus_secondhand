import sqlite3
import os

DB_NAME = 'campus_secondhand.db'

class DBConnection:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._conn = None
        return cls._instance

    def get_connection(self):
        if self._conn is None:
            self._conn = sqlite3.connect(DB_NAME)
            self._conn.row_factory = sqlite3.Row
        return self._conn

    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user (
                userId INTEGER PRIMARY KEY AUTOINCREMENT,
                studentId TEXT NOT NULL UNIQUE,
                userName TEXT NOT NULL,
                password TEXT NOT NULL,
                contact TEXT,
                role TEXT NOT NULL DEFAULT 'user',
                status TEXT NOT NULL DEFAULT '正常'
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS category (
                categoryId INTEGER PRIMARY KEY AUTOINCREMENT,
                categoryName TEXT NOT NULL UNIQUE,
                description TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS item (
                itemId INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                price REAL NOT NULL CHECK(price >= 0),
                condition TEXT NOT NULL,
                description TEXT,
                imagePath TEXT,
                status TEXT NOT NULL DEFAULT '在售',
                publishTime DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                ownerId INTEGER NOT NULL,
                categoryId INTEGER NOT NULL,
                FOREIGN KEY (ownerId) REFERENCES user(userId),
                FOREIGN KEY (categoryId) REFERENCES category(categoryId)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS favorite (
                favoriteId INTEGER PRIMARY KEY AUTOINCREMENT,
                userId INTEGER NOT NULL,
                itemId INTEGER NOT NULL,
                addTime DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (userId) REFERENCES user(userId),
                FOREIGN KEY (itemId) REFERENCES item(itemId),
                UNIQUE(userId, itemId)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS message (
                messageId INTEGER PRIMARY KEY AUTOINCREMENT,
                itemId INTEGER NOT NULL,
                userId INTEGER NOT NULL,
                content TEXT NOT NULL,
                leaveTime DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (itemId) REFERENCES item(itemId),
                FOREIGN KEY (userId) REFERENCES user(userId)
            )
        ''')

        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_item_owner ON item(ownerId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_item_category ON item(categoryId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_item_status ON item(status)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_favorite_user ON favorite(userId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_favorite_item ON favorite(itemId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_message_item ON message(itemId)')

        # 插入默认分类
        default_categories = [
            ('教材书籍', '各类教材、教辅、考试用书'),
            ('数码电子', '手机、电脑、平板、耳机等数码产品'),
            ('生活用品', '日常起居、洗漱、收纳等生活用品'),
            ('运动器材', '球类、健身器材、户外装备等'),
            ('服饰鞋包', '衣服、鞋子、包包等穿戴用品'),
        ]
        for name, desc in default_categories:
            cursor.execute(
                'INSERT OR IGNORE INTO category (categoryName, description) VALUES (?, ?)',
                (name, desc)
            )

        # 插入默认管理员账号 admin/123456
        import hashlib
        admin_pwd = hashlib.sha256('123456'.encode()).hexdigest()
        cursor.execute(
            '''INSERT OR IGNORE INTO user (userId, studentId, userName, password, contact, role, status)
               VALUES (1, 'admin', '管理员', ?, 'admin@nuaa.edu.cn', 'admin', '正常')''',
            (admin_pwd,)
        )

        conn.commit()

    def close(self):
        if self._conn:
            self._conn.close()
            self._conn = None
