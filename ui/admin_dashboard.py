from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget,
    QLineEdit, QMessageBox, QFrame, QGridLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from services.admin_service import AdminService
from models.category import Category

class AdminDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self._setup_ui()
        self.refresh_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(15)

        title = QLabel('⚙️ 管理员后台')
        title.setFont(QFont('微软雅黑', 16, QFont.Weight.Bold))
        layout.addWidget(title)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet('''
            QTabWidget::pane {
                background: white;
                border: 1px solid #ebeef5;
                border-radius: 8px;
            }
            QTabBar::tab {
                padding: 10px 20px;
                margin-right: 4px;
                background: #f5f7fa;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }
            QTabBar::tab:selected {
                background: white;
                font-weight: bold;
                color: #409eff;
            }
        ''')

        # 统计页
        self.stat_page = self._create_stat_page()
        self.tabs.addTab(self.stat_page, '📊 数据统计')

        # 用户管理页
        self.user_page = self._create_user_page()
        self.tabs.addTab(self.user_page, '👥 用户管理')

        # 商品管理页
        self.item_page = self._create_item_page()
        self.tabs.addTab(self.item_page, '📦 商品管理')

        # 分类管理页
        self.cat_page = self._create_category_page()
        self.tabs.addTab(self.cat_page, '🏷️ 分类管理')

        layout.addWidget(self.tabs)

    def _btn_style(self, bg, hover, border=None):
        """生成带完整边框和背景的按钮样式"""
        b = border or bg
        return f'''
            QPushButton {{
                padding: 5px 12px;
                font-size: 12px;
                background-color: {bg};
                color: white;
                border: 1px solid {b};
                border-radius: 4px;
            }}
            QPushButton:hover {{
                background-color: {hover};
                border: 1px solid {hover};
            }}
        '''

    def _create_stat_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        cards = QHBoxLayout()
        cards.setSpacing(20)

        self.card_items = self._stat_card('商品总量', '0', '#409eff')
        self.card_users = self._stat_card('注册用户', '0', '#67c23a')
        cards.addWidget(self.card_items)
        cards.addWidget(self.card_users)
        cards.addStretch()
        layout.addLayout(cards)

        self.cat_stat_table = QTableWidget()
        self.cat_stat_table.setColumnCount(2)
        self.cat_stat_table.setHorizontalHeaderLabels(['分类名称', '商品数量'])
        self.cat_stat_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.cat_stat_table.setStyleSheet('background: white; border-radius: 8px;')
        layout.addWidget(self.cat_stat_table)
        return page

    def _stat_card(self, title, value, color):
        card = QFrame()
        card.setFixedSize(200, 100)
        card.setStyleSheet(f'background: white; border-radius: 10px; border-left: 5px solid {color};')
        layout = QVBoxLayout(card)
        t = QLabel(title)
        t.setStyleSheet('color: #909399; font-size: 14px;')
        layout.addWidget(t)
        v = QLabel(value)
        v.setFont(QFont('微软雅黑', 24, QFont.Weight.Bold))
        v.setStyleSheet(f'color: {color};')
        layout.addWidget(v)
        card.value_label = v
        return card

    def _create_user_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        self.user_table = QTableWidget()
        self.user_table.setColumnCount(7)
        self.user_table.setHorizontalHeaderLabels(['ID', '学号', '姓名', '联系方式', '角色', '状态', '操作'])
        self.user_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.user_table.setStyleSheet('background: white; border-radius: 8px;')
        layout.addWidget(self.user_table)
        return page

    def _create_item_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        self.admin_item_table = QTableWidget()
        self.admin_item_table.setColumnCount(7)
        self.admin_item_table.setHorizontalHeaderLabels(['ID', '标题', '价格', '状态', '发布者', '时间', '操作'])
        self.admin_item_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.admin_item_table.setStyleSheet('background: white; border-radius: 8px;')
        layout.addWidget(self.admin_item_table)
        return page

    def _create_category_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        row = QHBoxLayout()
        self.cat_name_input = QLineEdit()
        self.cat_name_input.setPlaceholderText('分类名称')
        row.addWidget(self.cat_name_input)
        self.cat_desc_input = QLineEdit()
        self.cat_desc_input.setPlaceholderText('分类描述')
        row.addWidget(self.cat_desc_input)
        btn_add = QPushButton('➕ 新增分类')
        btn_add.setStyleSheet(self._btn_style('#67c23a', '#85ce61'))
        btn_add.clicked.connect(self._add_category)
        row.addWidget(btn_add)
        layout.addLayout(row)

        self.cat_table = QTableWidget()
        self.cat_table.setColumnCount(4)
        self.cat_table.setHorizontalHeaderLabels(['ID', '名称', '描述', '操作'])
        self.cat_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.cat_table.setStyleSheet('background: white; border-radius: 8px;')
        layout.addWidget(self.cat_table)
        return page

    def refresh_data(self):
        stats = AdminService.get_statistics()
        self.card_items.value_label.setText(str(stats['total_items']))
        self.card_users.value_label.setText(str(stats['total_users']))

        cat_stats = stats['category_stats']
        self.cat_stat_table.setRowCount(len(cat_stats))
        for i, cs in enumerate(cat_stats):
            self.cat_stat_table.setItem(i, 0, QTableWidgetItem(cs['categoryName']))
            self.cat_stat_table.setItem(i, 1, QTableWidgetItem(str(cs['cnt'])))

        self._load_users()
        self._load_items()
        self._load_categories()

    def _load_users(self):
        users = AdminService.get_all_users()
        self.user_table.setRowCount(len(users))
        for i, u in enumerate(users):
            self.user_table.setItem(i, 0, QTableWidgetItem(str(u['userId'])))
            self.user_table.setItem(i, 1, QTableWidgetItem(u['studentId']))
            self.user_table.setItem(i, 2, QTableWidgetItem(u['userName']))
            self.user_table.setItem(i, 3, QTableWidgetItem(u['contact'] or ''))
            self.user_table.setItem(i, 4, QTableWidgetItem(u['role']))
            self.user_table.setItem(i, 5, QTableWidgetItem(u['status']))

            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(4, 2, 4, 2)
            btn_layout.setSpacing(6)
            if u['status'] == '正常' and u['role'] != 'admin':
                btn_ban = QPushButton('封禁')
                btn_ban.setStyleSheet(self._btn_style('#f56c6c', '#f78989'))
                btn_ban.clicked.connect(lambda checked, uid=u['userId']: self._ban_user(uid))
                btn_layout.addWidget(btn_ban)
            elif u['status'] == '封禁':
                btn_unban = QPushButton('解封')
                btn_unban.setStyleSheet(self._btn_style('#67c23a', '#85ce61'))
                btn_unban.clicked.connect(lambda checked, uid=u['userId']: self._unban_user(uid))
                btn_layout.addWidget(btn_unban)
            btn_layout.addStretch()
            self.user_table.setCellWidget(i, 6, btn_widget)

    def _load_items(self):
        items = AdminService.get_all_items()
        self.admin_item_table.setRowCount(len(items))
        for i, it in enumerate(items):
            self.admin_item_table.setItem(i, 0, QTableWidgetItem(str(it['itemId'])))
            self.admin_item_table.setItem(i, 1, QTableWidgetItem(it['title']))
            self.admin_item_table.setItem(i, 2, QTableWidgetItem(f"{it['price']:.2f}"))
            self.admin_item_table.setItem(i, 3, QTableWidgetItem(it['status']))
            self.admin_item_table.setItem(i, 4, QTableWidgetItem(str(it['ownerId'])))
            self.admin_item_table.setItem(i, 5, QTableWidgetItem(str(it['publishTime'])[:16]))

            btn_del = QPushButton('删除')
            btn_del.setStyleSheet(self._btn_style('#f56c6c', '#f78989'))
            btn_del.clicked.connect(lambda checked, iid=it['itemId']: self._delete_item(iid))
            self.admin_item_table.setCellWidget(i, 6, btn_del)

    def _load_categories(self):
        cats = Category.get_all()
        self.cat_table.setRowCount(len(cats))
        for i, cat in enumerate(cats):
            self.cat_table.setItem(i, 0, QTableWidgetItem(str(cat.categoryId)))
            self.cat_table.setItem(i, 1, QTableWidgetItem(cat.categoryName))
            self.cat_table.setItem(i, 2, QTableWidgetItem(cat.description or ''))

            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(4, 2, 4, 2)
            btn_del = QPushButton('删除')
            btn_del.setStyleSheet(self._btn_style('#f56c6c', '#f78989'))
            btn_del.clicked.connect(lambda checked, cid=cat.categoryId: self._delete_category(cid))
            btn_layout.addWidget(btn_del)
            btn_layout.addStretch()
            self.cat_table.setCellWidget(i, 3, btn_widget)

    def _ban_user(self, userId):
        AdminService.ban_user(userId)
        QMessageBox.information(self, '提示', '用户已封禁')
        self._load_users()

    def _unban_user(self, userId):
        AdminService.unban_user(userId)
        QMessageBox.information(self, '提示', '用户已解封')
        self._load_users()

    def _delete_item(self, itemId):
        reply = QMessageBox.question(self, '确认', '确定强制删除该商品？',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            AdminService.delete_item(itemId)
            self._load_items()
            self.refresh_data()

    def _add_category(self):
        name = self.cat_name_input.text().strip()
        desc = self.cat_desc_input.text().strip()
        ok, msg = AdminService.manage_category('add', {'name': name, 'description': desc})
        if ok:
            QMessageBox.information(self, '成功', msg)
            self.cat_name_input.clear()
            self.cat_desc_input.clear()
            self._load_categories()
            self.refresh_data()
        else:
            QMessageBox.warning(self, '失败', msg)

    def _delete_category(self, categoryId):
        reply = QMessageBox.question(self, '确认', '确定删除该分类？',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            ok, msg = AdminService.manage_category('delete', {'categoryId': categoryId})
            if ok:
                self._load_categories()
                self.refresh_data()
            else:
                QMessageBox.warning(self, '失败', msg)
