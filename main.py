import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from db.db_connection import DBConnection
from ui.login_window import LoginWindow

def main():
    # 初始化数据库
    db = DBConnection()
    db.init_database()

    # 启用高DPI支持
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)

    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    # 设置全局默认字体，确保中文显示正常
    font = QFont('Microsoft YaHei', 10)
    app.setFont(font)

    # 应用程序级样式表：确保 QMessageBox 按钮始终可见（深色文字 + 浅色背景）
    app.setStyleSheet('''
        QMessageBox {
            background-color: #ffffff;
        }
        QMessageBox QLabel {
            color: #303133;
            font-size: 14px;
        }
        QMessageBox QPushButton {
            padding: 6px 18px;
            border-radius: 4px;
            background-color: #ffffff;
            color: #303133;
            border: 1px solid #dcdfe6;
            font-size: 13px;
            min-width: 60px;
            font-family: "Microsoft YaHei", "SimHei", sans-serif;
        }
        QMessageBox QPushButton:hover {
            background-color: #ecf5ff;
            color: #409eff;
            border: 1px solid #409eff;
        }
    ''')

    window = LoginWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == '__main__':
    main()
