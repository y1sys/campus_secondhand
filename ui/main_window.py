from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QListWidget, QListWidgetItem, QLabel, QLineEdit,
    QPushButton, QStackedWidget, QMessageBox
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QIcon

class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.current_user = user
        self.setWindowTitle('校园二手物品交易平台')
        self.setMinimumSize(1000, 700)
        self.resize(1100, 750)
        self._setup_ui()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 左侧导航栏
        self.nav = QListWidget()
        self.nav.setFixedWidth(160)
        self.nav.setStyleSheet('''
            QListWidget {
                background-color: #2c3e50;
                border: none;
                outline: none;
            }
            QListWidget::item {
                color: #bdc3c7;
                padding: 15px 20px;
                font-size: 14px;
            }
            QListWidget::item:selected {
                background-color: #34495e;
                color: #ecf0f1;
                font-weight: bold;
            }
            QListWidget::item:hover {
                background-color: #34495e;
            }
        ''')
        nav_items = ['🏠 首页浏览', '📝 发布商品', '⭐ 我的收藏', '👤 个人中心']
        if self.current_user.role == 'admin':
            nav_items.append('⚙️ 后台管理')
        nav_items.append('🚪 退出登录')
        for item in nav_items:
            self.nav.addItem(item)
        self.nav.setCurrentRow(0)
        self.nav.currentRowChanged.connect(self._on_nav_changed)
        main_layout.addWidget(self.nav)

        # 右侧内容区
        self.content = QStackedWidget()
        self.content.setStyleSheet('background-color: #f5f7fa;')

        from ui.home_page import HomePage
        from ui.publish_page import PublishPage
        from ui.favorite_page import FavoritePage
        from ui.personal_page import PersonalPage
        from ui.admin_dashboard import AdminDashboard

        self.home_page = HomePage(self.current_user)
        self.publish_page = PublishPage(self.current_user)
        self.favorite_page = FavoritePage(self.current_user)
        self.personal_page = PersonalPage(self.current_user)
        self.admin_page = AdminDashboard() if self.current_user.role == 'admin' else None

        self.content.addWidget(self.home_page)
        self.content.addWidget(self.publish_page)
        self.content.addWidget(self.favorite_page)
        self.content.addWidget(self.personal_page)
        if self.admin_page:
            self.content.addWidget(self.admin_page)
        main_layout.addWidget(self.content, 1)

        # 全局样式
        self.setStyleSheet('''
            QLineEdit {
                padding: 8px;
                border: 1px solid #dcdfe6;
                border-radius: 4px;
                background: white;
            }
            QPushButton {
                padding: 8px 16px;
                border-radius: 4px;
                background-color: #409eff;
                color: white;
                border: 1px solid #409eff;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #66b1ff;
                border: 1px solid #66b1ff;
            }
            QPushButton#danger {
                background-color: #f56c6c;
                border: 1px solid #f56c6c;
            }
            QPushButton#danger:hover {
                background-color: #f78989;
                border: 1px solid #f78989;
            }
            QPushButton#success {
                background-color: #67c23a;
                border: 1px solid #67c23a;
            }
            QPushButton#success:hover {
                background-color: #85ce61;
                border: 1px solid #85ce61;
            }
            QPushButton#warning {
                background-color: #e6a23c;
                border: 1px solid #e6a23c;
            }
            QPushButton#warning:hover {
                background-color: #ebb563;
                border: 1px solid #ebb563;
            }
            QComboBox {
                padding: 6px;
                border: 1px solid #dcdfe6;
                border-radius: 4px;
                background: white;
            }
            QComboBox::drop-down {
                border: none;
                width: 24px;
            }
            QComboBox QAbstractItemView {
                background: white;
                border: 1px solid #dcdfe6;
                selection-background-color: #ecf5ff;
                selection-color: #409eff;
            }
            QComboBox QAbstractItemView::item {
                padding: 8px 12px;
                min-height: 24px;
            }
            QComboBox QAbstractItemView::item:hover {
                background-color: #f5f7fa;
                color: #303133;
            }
            QComboBox QAbstractItemView::item:selected {
                background-color: #ecf5ff;
                color: #409eff;
            }
            QTextEdit {
                border: 1px solid #dcdfe6;
                border-radius: 4px;
                background: white;
                padding: 8px;
            }
        ''')

    def _on_nav_changed(self, index):
        nav_text = self.nav.item(index).text()
        if '退出登录' in nav_text:
            reply = QMessageBox.question(
                self, '确认退出', '确定要退出登录吗？',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.close()
                from ui.login_window import LoginWindow
                self.login_window = LoginWindow()
                self.login_window.show()
            else:
                self.nav.setCurrentRow(self.content.currentIndex())
            return

        if self.admin_page:
            if index == 4:
                self.admin_page.refresh_data()
            self.content.setCurrentIndex(index)
        else:
            self.content.setCurrentIndex(index)

    def refresh_home(self):
        self.home_page.load_items()
