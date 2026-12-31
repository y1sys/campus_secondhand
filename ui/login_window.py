from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QStackedWidget, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from models.user import User

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('校园二手物品交易平台')
        self.setFixedSize(420, 380)
        self.current_user = None
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 标题
        title = QLabel('校园二手物品交易平台')
        title.setFont(QFont('微软雅黑', 18, QFont.Weight.Bold))
        title.setStyleSheet('color: #2c3e50;')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        subtitle = QLabel('南京航空航天大学')
        subtitle.setFont(QFont('微软雅黑', 10))
        subtitle.setStyleSheet('color: #7f8c8d;')
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(subtitle)
        main_layout.addSpacing(20)

        # 堆叠窗口：登录 / 注册
        self.stack = QStackedWidget()
        self.stack.setFixedWidth(360)
        self.login_page = self._create_login_page()
        self.register_page = self._create_register_page()
        self.stack.addWidget(self.login_page)
        self.stack.addWidget(self.register_page)
        main_layout.addWidget(self.stack, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setStyleSheet('''
            QWidget {
                background-color: #f5f7fa;
            }
            QLineEdit {
                padding: 10px;
                border: 1px solid #dcdfe6;
                border-radius: 6px;
                background: white;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid #409eff;
            }
            QPushButton {
                padding: 10px 20px;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                color: white;
                background-color: #409eff;
                border: none;
            }
            QPushButton:hover {
                background-color: #66b1ff;
            }
            QPushButton#secondary {
                background-color: transparent;
                color: #409eff;
                border: 1px solid #409eff;
            }
            QPushButton#secondary:hover {
                background-color: #ecf5ff;
            }
        ''')

    def _create_login_page(self):
        page = QFrame()
        layout = QVBoxLayout(page)
        layout.setSpacing(12)

        self.login_id = QLineEdit()
        self.login_id.setPlaceholderText('学号 / 工号')
        layout.addWidget(self.login_id)

        self.login_pwd = QLineEdit()
        self.login_pwd.setPlaceholderText('密码')
        self.login_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.login_pwd)

        btn_login = QPushButton('登 录')
        btn_login.clicked.connect(self._handle_login)
        layout.addWidget(btn_login)

        btn_switch = QPushButton('还没有账号？立即注册')
        btn_switch.setObjectName('secondary')
        btn_switch.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        layout.addWidget(btn_switch)
        return page

    def _create_register_page(self):
        page = QFrame()
        layout = QVBoxLayout(page)
        layout.setSpacing(10)

        self.reg_id = QLineEdit()
        self.reg_id.setPlaceholderText('学号 / 工号')
        layout.addWidget(self.reg_id)

        self.reg_name = QLineEdit()
        self.reg_name.setPlaceholderText('真实姓名')
        layout.addWidget(self.reg_name)

        self.reg_pwd = QLineEdit()
        self.reg_pwd.setPlaceholderText('密码（至少6位）')
        self.reg_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.reg_pwd)

        self.reg_contact = QLineEdit()
        self.reg_contact.setPlaceholderText('联系方式（手机/邮箱）')
        layout.addWidget(self.reg_contact)

        btn_reg = QPushButton('注 册')
        btn_reg.clicked.connect(self._handle_register)
        layout.addWidget(btn_reg)

        btn_switch = QPushButton('已有账号？返回登录')
        btn_switch.setObjectName('secondary')
        btn_switch.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        layout.addWidget(btn_switch)
        return page

    def _handle_login(self):
        studentId = self.login_id.text().strip()
        password = self.login_pwd.text().strip()
        user, msg = User.login(studentId, password)
        if user:
            self.current_user = user
            QMessageBox.information(self, '登录成功', f'欢迎，{user.userName}！')
            self.close()
            from ui.main_window import MainWindow
            self.main_window = MainWindow(user)
            self.main_window.show()
        else:
            QMessageBox.warning(self, '登录失败', msg)

    def _handle_register(self):
        studentId = self.reg_id.text().strip()
        userName = self.reg_name.text().strip()
        password = self.reg_pwd.text().strip()
        contact = self.reg_contact.text().strip()
        ok, msg = User.register(studentId, userName, password, contact)
        if ok:
            QMessageBox.information(self, '注册成功', msg)
            self.stack.setCurrentIndex(0)
        else:
            QMessageBox.warning(self, '注册失败', msg)
