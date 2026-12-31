from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QScrollArea, QFrame, QGridLayout,
    QMessageBox, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap
from models.item import Item
from models.category import Category
from services.search_service import SearchService
from models.favorite import Favorite
import os

class ItemCard(QFrame):
    clicked = pyqtSignal(int)

    def __init__(self, item_data):
        super().__init__()
        self.item_id = item_data['itemId']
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
            QLabel#title {
                font-size: 14px;
                color: #303133;
                font-weight: bold;
            }
            QLabel#price {
                font-size: 16px;
                color: #f56c6c;
                font-weight: bold;
            }
            QLabel#condition {
                font-size: 11px;
                color: #67c23a;
                background-color: #f0f9eb;
                padding: 2px 6px;
                border-radius: 4px;
            }
        ''')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # 图片
        img_label = QLabel()
        img_label.setFixedHeight(140)
        img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        img_label.setStyleSheet('background-color: #f5f7fa; border-radius: 6px;')
        if item_data.get('imagePath') and os.path.exists(item_data['imagePath']):
            pixmap = QPixmap(item_data['imagePath']).scaled(200, 140, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            img_label.setPixmap(pixmap)
        else:
            img_label.setText('暂无图片')
            img_label.setStyleSheet('background-color: #f5f7fa; border-radius: 6px; color: #909399; font-size: 12px;')
        layout.addWidget(img_label)

        # 标题
        title = QLabel(item_data['title'])
        title.setObjectName('title')
        title.setWordWrap(True)
        layout.addWidget(title)

        # 价格和标签行
        row = QHBoxLayout()
        price = QLabel(f'¥{item_data["price"]:.2f}')
        price.setObjectName('price')
        row.addWidget(price)
        cond = QLabel(item_data['condition'])
        cond.setObjectName('condition')
        row.addWidget(cond)
        row.addStretch()
        layout.addLayout(row)

        # 发布时间
        time = QLabel(str(item_data['publishTime'])[:10])
        time.setStyleSheet('color: #909399; font-size: 11px;')
        layout.addWidget(time)

    def mousePressEvent(self, event):
        self.clicked.emit(self.item_id)

class HomePage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.current_user = user
        self.categories = []
        self._setup_ui()
        self.load_categories()
        self.load_items()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 顶部搜索栏
        top = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('搜索商品名称...')
        self.search_input.returnPressed.connect(self.load_items)
        top.addWidget(self.search_input)

        self.category_combo = QComboBox()
        self.category_combo.addItem('全部分类', 0)
        self.category_combo.currentIndexChanged.connect(self.load_items)
        top.addWidget(self.category_combo)

        self.sort_combo = QComboBox()
        self.sort_combo.addItems(['最新发布', '价格升序', '价格降序'])
        self.sort_combo.currentIndexChanged.connect(self.load_items)
        top.addWidget(self.sort_combo)

        btn_search = QPushButton('🔍 搜索')
        btn_search.setToolTip('点击搜索商品')
        btn_search.setStyleSheet('''
            QPushButton {
                padding: 8px 18px;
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
        ''')
        btn_search.clicked.connect(self.load_items)
        top.addWidget(btn_search)

        btn_refresh = QPushButton('🔄 刷新')
        btn_refresh.setToolTip('重新加载商品列表')
        btn_refresh.setStyleSheet('''
            QPushButton {
                padding: 8px 18px;
                border-radius: 4px;
                background-color: #67c23a;
                color: white;
                border: 1px solid #67c23a;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #85ce61;
                border: 1px solid #85ce61;
            }
        ''')
        btn_refresh.clicked.connect(self.load_items)
        top.addWidget(btn_refresh)
        layout.addLayout(top)

        # 分类快捷标签
        self.tags_layout = QHBoxLayout()
        self.tags_layout.setSpacing(10)
        layout.addLayout(self.tags_layout)

        # 商品列表区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet('border: none; background: transparent;')
        self.items_container = QWidget()
        self.items_grid = QGridLayout(self.items_container)
        self.items_grid.setSpacing(15)
        self.items_grid.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(self.items_container)
        layout.addWidget(scroll)

    def load_categories(self):
        self.categories = Category.get_all()
        self.category_combo.clear()
        self.category_combo.addItem('全部分类', 0)
        for cat in self.categories:
            self.category_combo.addItem(cat.categoryName, cat.categoryId)

        # 清空并重新添加标签按钮
        while self.tags_layout.count():
            item = self.tags_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        btn_all = QPushButton('全部')
        btn_all.setCheckable(True)
        btn_all.setChecked(True)
        btn_all.setStyleSheet('padding: 5px 12px; border-radius: 12px; background: #409eff; color: white;')
        btn_all.clicked.connect(lambda: self._on_tag_clicked(0, btn_all))
        self.tags_layout.addWidget(btn_all)
        self.tag_buttons = {0: btn_all}

        for cat in self.categories:
            btn = QPushButton(cat.categoryName)
            btn.setCheckable(True)
            btn.setStyleSheet('padding: 5px 12px; border-radius: 12px; background: white; color: #606266; border: 1px solid #dcdfe6;')
            btn.clicked.connect(lambda checked, cid=cat.categoryId, b=btn: self._on_tag_clicked(cid, b))
            self.tags_layout.addWidget(btn)
            self.tag_buttons[cat.categoryId] = btn
        self.tags_layout.addStretch()

    def _on_tag_clicked(self, cid, btn):
        for b in self.tag_buttons.values():
            b.setChecked(False)
            b.setStyleSheet('padding: 5px 12px; border-radius: 12px; background: white; color: #606266; border: 1px solid #dcdfe6;')
        btn.setChecked(True)
        btn.setStyleSheet('padding: 5px 12px; border-radius: 12px; background: #409eff; color: white;')
        idx = self.category_combo.findData(cid)
        if idx >= 0:
            self.category_combo.setCurrentIndex(idx)
        self.load_items()

    def load_items(self):
        keyword = self.search_input.text().strip()
        categoryId = self.category_combo.currentData()
        sortOrder = self.sort_combo.currentText()

        items = SearchService.search_items(keyword, categoryId if categoryId != 0 else None, sortOrder)

        # 清空网格
        while self.items_grid.count():
            item = self.items_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not items:
            label = QLabel('暂无商品，去发布一个吧！')
            label.setStyleSheet('color: #909399; font-size: 16px; margin-top: 50px;')
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_grid.addWidget(label, 0, 0)
            return

        row, col = 0, 0
        for item in items:
            card = ItemCard(item.__dict__)
            card.clicked.connect(self._on_item_click)
            self.items_grid.addWidget(card, row, col)
            col += 1
            if col >= 4:
                col = 0
                row += 1

    def _on_item_click(self, itemId):
        from ui.item_detail_dialog import ItemDetailDialog
        dialog = ItemDetailDialog(itemId, self.current_user)
        dialog.exec()
        self.load_items()
