from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QListWidget, QListWidgetItem, QMessageBox, QScrollArea, QWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap
from services.search_service import SearchService
from models.favorite import Favorite
from models.message import Message
from dao.user_dao import UserDao
import os

class ItemDetailDialog(QDialog):
    def __init__(self, itemId, user):
        super().__init__()
        self.item_id = itemId
        self.current_user = user
        self.setWindowTitle('商品详情')
        self.setMinimumSize(700, 550)
        self.resize(750, 600)
        self._setup_ui()
        self.load_data()

    def _setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # 左侧：图片和基本信息
        left = QVBoxLayout()
        self.img_label = QLabel()
        self.img_label.setFixedSize(300, 260)
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_label.setStyleSheet('background: #f5f7fa; border-radius: 8px;')
        self.img_label.setCursor(Qt.CursorShape.PointingHandCursor)
        self.img_label.setToolTip('点击图片可放大查看')
        self.img_label.mousePressEvent = self._on_image_click
        left.addWidget(self.img_label)

        self.title_label = QLabel()
        self.title_label.setFont(QFont('微软雅黑', 16, QFont.Weight.Bold))
        self.title_label.setStyleSheet('color: #303133; margin-top: 10px;')
        left.addWidget(self.title_label)

        row = QHBoxLayout()
        self.price_label = QLabel()
        self.price_label.setFont(QFont('微软雅黑', 20, QFont.Weight.Bold))
        self.price_label.setStyleSheet('color: #f56c6c;')
        row.addWidget(self.price_label)

        self.condition_label = QLabel()
        self.condition_label.setStyleSheet('background: #f0f9eb; color: #67c23a; padding: 4px 10px; border-radius: 4px;')
        row.addWidget(self.condition_label)
        row.addStretch()
        left.addLayout(row)

        self.time_label = QLabel()
        self.time_label.setStyleSheet('color: #909399; font-size: 12px;')
        left.addWidget(self.time_label)

        self.desc_label = QLabel()
        self.desc_label.setWordWrap(True)
        self.desc_label.setStyleSheet('color: #606266; margin-top: 8px;')
        left.addWidget(self.desc_label)

        self.seller_label = QLabel()
        self.seller_label.setStyleSheet('color: #409eff; margin-top: 10px;')
        left.addWidget(self.seller_label)

        self.btn_fav = QPushButton('⭐ 加入收藏')
        self._set_fav_btn_style(True)
        self.btn_fav.clicked.connect(self._toggle_favorite)
        left.addWidget(self.btn_fav)
        left.addStretch()
        main_layout.addLayout(left, 1)

        # 右侧：留言
        right = QVBoxLayout()
        right_title = QLabel('💬 留言沟通')
        right_title.setFont(QFont('微软雅黑', 14, QFont.Weight.Bold))
        right.addWidget(right_title)

        self.msg_list = QListWidget()
        self.msg_list.setStyleSheet('''
            QListWidget {
                background: white;
                border: 1px solid #ebeef5;
                border-radius: 6px;
                padding: 8px;
                outline: none;
            }
            QListWidget::item {
                border-bottom: 1px solid #f0f0f0;
                padding: 10px 6px;
                color: #303133;
                background: transparent;
            }
            QListWidget::item:hover {
                background-color: #f5f7fa;
            }
            QListWidget::item:selected {
                background-color: #ecf5ff;
                color: #409eff;
                border: 1px solid #409eff;
                border-radius: 4px;
            }
        ''')
        right.addWidget(self.msg_list)

        self.msg_input = QTextEdit()
        self.msg_input.setPlaceholderText('写下你的留言（不超过200字）...')
        self.msg_input.setMaximumHeight(80)
        right.addWidget(self.msg_input)

        btn_msg = QPushButton('📨 发送留言')
        btn_msg.setStyleSheet('''
            QPushButton {
                padding: 10px 20px;
                border-radius: 6px;
                font-size: 13px;
                background-color: #409eff;
                color: white;
                border: 1px solid #409eff;
            }
            QPushButton:hover {
                background-color: #66b1ff;
                border: 1px solid #66b1ff;
            }
        ''')
        btn_msg.clicked.connect(self._send_message)
        right.addWidget(btn_msg)
        main_layout.addLayout(right, 1)

    def _on_image_click(self, event):
        if hasattr(self, 'item') and self.item.imagePath and os.path.exists(self.item.imagePath):
            from ui.image_viewer_dialog import ImageViewerDialog
            viewer = ImageViewerDialog(self.item.imagePath, self)
            viewer.exec()

    def _set_fav_btn_style(self, is_add):
        if is_add:
            self.btn_fav.setStyleSheet('''
                QPushButton {
                    padding: 10px 20px;
                    border-radius: 6px;
                    font-size: 13px;
                    background-color: #67c23a;
                    color: white;
                    border: 1px solid #67c23a;
                }
                QPushButton:hover {
                    background-color: #85ce61;
                    border: 1px solid #85ce61;
                }
            ''')
        else:
            self.btn_fav.setStyleSheet('''
                QPushButton {
                    padding: 10px 20px;
                    border-radius: 6px;
                    font-size: 13px;
                    background-color: #f56c6c;
                    color: white;
                    border: 1px solid #f56c6c;
                }
                QPushButton:hover {
                    background-color: #f78989;
                    border: 1px solid #f78989;
                }
            ''')

    def load_data(self):
        item = SearchService.get_item_detail(self.item_id)
        if not item:
            return
        self.item = item

        self.title_label.setText(item.title)
        self.price_label.setText(f'¥{item.price:.2f}')
        self.condition_label.setText(item.condition)
        self.time_label.setText(f'发布时间: {item.publishTime}')
        self.desc_label.setText(item.description or '暂无描述')

        if item.imagePath and os.path.exists(item.imagePath):
            pixmap = QPixmap(item.imagePath).scaled(300, 260, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.img_label.setPixmap(pixmap)
        else:
            self.img_label.setText('暂无图片')

        seller = UserDao().find_by_id(item.ownerId)
        if seller:
            self.seller_label.setText(f'卖家: {seller["userName"]}  联系: {seller["contact"] or "未填写"}')

        if Favorite.is_favorite(self.current_user.userId, self.item_id):
            self.btn_fav.setText('❌ 取消收藏')
            self._set_fav_btn_style(False)
        else:
            self.btn_fav.setText('⭐ 加入收藏')
            self._set_fav_btn_style(True)

        self._load_messages()

    def _load_messages(self):
        self.msg_list.clear()
        messages = Message.get_messages(self.item_id)
        if not messages:
            self.msg_list.addItem('暂无留言，来说两句吧~')
            return
        for msg in messages:
            text = f'{msg["userName"]} ({msg["leaveTime"]}):\n{msg["content"]}'
            item = QListWidgetItem(text)
            self.msg_list.addItem(item)

    def _toggle_favorite(self):
        if Favorite.is_favorite(self.current_user.userId, self.item_id):
            Favorite.remove_by_user_item(self.current_user.userId, self.item_id)
            self.btn_fav.setText('⭐ 加入收藏')
            self._set_fav_btn_style(True)
            QMessageBox.information(self, '提示', '已取消收藏')
        else:
            ok, msg = Favorite.add_favorite(self.current_user.userId, self.item_id)
            if ok:
                self.btn_fav.setText('❌ 取消收藏')
                self._set_fav_btn_style(False)
                QMessageBox.information(self, '成功', msg)
            else:
                QMessageBox.warning(self, '失败', msg)

    def _send_message(self):
        content = self.msg_input.toPlainText().strip()
        ok, msg = Message.add_message(self.item_id, self.current_user.userId, content)
        if ok:
            self.msg_input.clear()
            self._load_messages()
        else:
            QMessageBox.warning(self, '失败', msg)
