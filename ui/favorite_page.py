from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QGridLayout, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap
from models.favorite import Favorite
import os

class FavCard(QFrame):
    clicked = pyqtSignal(int)

    def __init__(self, fav):
        super().__init__()
        self.item_id = fav['itemId']
        self.setFixedSize(220, 280)
        self.setStyleSheet('''
            QFrame {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #ebeef5;
            }
            QFrame:hover {
                border: 1px solid #409eff;
            }
        ''')
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip('点击查看商品详情')

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        img = QLabel()
        img.setFixedHeight(130)
        img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        img.setStyleSheet('background: #f5f7fa; border-radius: 6px;')
        if fav.get('imagePath') and os.path.exists(fav['imagePath']):
            pixmap = QPixmap(fav['imagePath']).scaled(200, 130, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            img.setPixmap(pixmap)
        else:
            img.setText('暂无图片')
            img.setStyleSheet('background: #f5f7fa; border-radius: 6px; color: #909399; font-size: 12px;')
        layout.addWidget(img)

        title = QLabel(fav['title'])
        title.setFont(QFont('微软雅黑', 12, QFont.Weight.Bold))
        title.setStyleSheet('color: #303133;')
        title.setWordWrap(True)
        layout.addWidget(title)

        price = QLabel(f'¥{fav["price"]:.2f}')
        price.setStyleSheet('color: #f56c6c; font-size: 15px; font-weight: bold;')
        layout.addWidget(price)

        btn_remove = QPushButton('移除收藏')
        btn_remove.setToolTip('从收藏夹中移除该商品')
        btn_remove.setStyleSheet('''
            QPushButton {
                padding: 6px;
                font-size: 12px;
                background-color: #f56c6c;
                color: white;
                border: 1px solid #f56c6c;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #f78989;
                border: 1px solid #f78989;
            }
        ''')
        btn_remove.clicked.connect(lambda: self._on_remove(fav['favoriteId']))
        layout.addWidget(btn_remove)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.item_id)

    def _on_remove(self, favoriteId):
        reply = QMessageBox.question(self, '确认', '确定移除该收藏？',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            Favorite.remove_favorite(favoriteId)
            parent = self.parent()
            while parent and not hasattr(parent, 'load_favorites'):
                parent = parent.parent()
            if parent:
                parent.load_favorites()

class FavoritePage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.current_user = user
        self._setup_ui()
        self.load_favorites()

    def showEvent(self, event):
        super().showEvent(event)
        self.load_favorites()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)

        title = QLabel('⭐ 我的收藏')
        title.setFont(QFont('微软雅黑', 16, QFont.Weight.Bold))
        layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet('border: none; background: transparent;')
        self.container = QWidget()
        self.grid = QGridLayout(self.container)
        self.grid.setSpacing(15)
        self.grid.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(self.container)
        layout.addWidget(scroll)

    def load_favorites(self):
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        favorites = Favorite.get_favorites(self.current_user.userId)
        if not favorites:
            label = QLabel('暂无收藏商品，去首页逛逛吧！')
            label.setStyleSheet('color: #909399; font-size: 16px; margin-top: 50px;')
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.grid.addWidget(label, 0, 0)
            return

        row, col = 0, 0
        for fav in favorites:
            card = FavCard(fav)
            card.clicked.connect(self._on_card_click)
            self.grid.addWidget(card, row, col)
            col += 1
            if col >= 4:
                col = 0
                row += 1

    def _on_card_click(self, itemId):
        from ui.item_detail_dialog import ItemDetailDialog
        dialog = ItemDetailDialog(itemId, self.current_user)
        dialog.exec()
        self.load_favorites()
