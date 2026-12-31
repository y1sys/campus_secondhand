from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QTextEdit, QFileDialog, QMessageBox,
    QDoubleSpinBox, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap
from models.item import Item
from models.category import Category
from services.search_service import SearchService
import shutil
import os

class EditItemDialog(QDialog):
    def __init__(self, itemId, user):
        super().__init__()
        self.item_id = itemId
        self.current_user = user
        self.image_path = ''
        self.setWindowTitle('编辑商品')
        self.setMinimumSize(500, 480)
        self._setup_ui()
        self.load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)

        title = QLabel('✏️ 编辑商品信息')
        title.setFont(QFont('微软雅黑', 16, QFont.Weight.Bold))
        title.setStyleSheet('color: #303133;')
        layout.addWidget(title)

        form = QFrame()
        form.setStyleSheet('background: white; border-radius: 10px; padding: 20px;')
        form_layout = QVBoxLayout(form)
        form_layout.setSpacing(12)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel('物品名称:'))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText('请输入物品名称（不超过50字）')
        row1.addWidget(self.title_input)
        form_layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel('物品分类:'))
        self.category_combo = QComboBox()
        row2.addWidget(self.category_combo)
        row2.addWidget(QLabel('价格(元):'))
        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0, 99999)
        self.price_input.setDecimals(2)
        row2.addWidget(self.price_input)
        row2.addStretch()
        form_layout.addLayout(row2)

        row3 = QHBoxLayout()
        row3.addWidget(QLabel('新旧程度:'))
        self.condition_combo = QComboBox()
        self.condition_combo.addItems(['全新', '九成新', '八成新', '七成新', '六成新', '旧'])
        row3.addWidget(self.condition_combo)
        row3.addStretch()
        form_layout.addLayout(row3)

        row4 = QHBoxLayout()
        row4.addWidget(QLabel('详细描述:'))
        row4.addStretch()
        form_layout.addLayout(row4)
        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText('请描述物品的品牌、规格、使用情况等（不超过500字）')
        self.desc_input.setMaximumHeight(100)
        form_layout.addWidget(self.desc_input)

        row5 = QHBoxLayout()
        self.img_preview = QLabel('暂无图片')
        self.img_preview.setFixedSize(200, 140)
        self.img_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_preview.setStyleSheet('background: #f5f7fa; border: 1px dashed #dcdfe6; color: #909399;')
        row5.addWidget(self.img_preview)

        btn_upload = QPushButton('📷 更换图片')
        btn_upload.clicked.connect(self._choose_image)
        row5.addWidget(btn_upload)
        row5.addStretch()
        form_layout.addLayout(row5)

        layout.addWidget(form)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_save = QPushButton('💾 保存修改')
        btn_save.setStyleSheet('''
            QPushButton {
                padding: 10px 24px;
                border-radius: 6px;
                background-color: #409eff;
                color: white;
                border: none;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #66b1ff;
            }
        ''')
        btn_save.clicked.connect(self._save)
        btn_row.addWidget(btn_save)

        btn_cancel = QPushButton('取消')
        btn_cancel.setStyleSheet('''
            QPushButton {
                padding: 10px 24px;
                border-radius: 6px;
                background-color: #909399;
                color: white;
                border: none;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #a6a9ad;
            }
        ''')
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)
        layout.addLayout(btn_row)

        self.load_categories()

    def load_categories(self):
        self.category_combo.clear()
        cats = Category.get_all()
        for cat in cats:
            self.category_combo.addItem(cat.categoryName, cat.categoryId)

    def load_data(self):
        item = SearchService.get_item_detail(self.item_id)
        if not item:
            return
        self.title_input.setText(item.title)
        self.price_input.setValue(item.price)
        self.condition_combo.setCurrentText(item.condition)
        self.desc_input.setPlainText(item.description or '')
        self.image_path = item.imagePath or ''

        idx = self.category_combo.findData(item.categoryId)
        if idx >= 0:
            self.category_combo.setCurrentIndex(idx)

        if self.image_path and os.path.exists(self.image_path):
            pixmap = QPixmap(self.image_path).scaled(200, 140, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.img_preview.setPixmap(pixmap)
            self.img_preview.setStyleSheet('background: white; border: 1px solid #dcdfe6;')
        else:
            self.img_preview.setText('暂无图片')
            self.img_preview.setStyleSheet('background: #f5f7fa; border: 1px dashed #dcdfe6; color: #909399;')

    def _choose_image(self):
        path, _ = QFileDialog.getOpenFileName(self, '选择图片', '', 'Images (*.png *.jpg *.jpeg *.bmp)')
        if path:
            self.image_path = path
            pixmap = QPixmap(path).scaled(200, 140, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.img_preview.setPixmap(pixmap)
            self.img_preview.setStyleSheet('background: white; border: 1px solid #dcdfe6;')

    def _save(self):
        item_data = {
            'title': self.title_input.text().strip(),
            'price': self.price_input.value(),
            'condition': self.condition_combo.currentText(),
            'description': self.desc_input.toPlainText().strip(),
            'imagePath': self._copy_image() if self.image_path and not self.image_path.startswith('images/') else self.image_path,
            'categoryId': self.category_combo.currentData(),
        }
        ok, msg = Item.update_item(self.item_id, item_data)
        if ok:
            QMessageBox.information(self, '成功', msg)
            self.accept()
        else:
            QMessageBox.warning(self, '失败', msg)

    def _copy_image(self):
        if not self.image_path:
            return ''
        if self.image_path.startswith('images/'):
            return self.image_path
        img_dir = 'images'
        if not os.path.exists(img_dir):
            os.makedirs(img_dir)
        ext = os.path.splitext(self.image_path)[1]
        import time
        new_name = f'{img_dir}/img_{int(time.time()*1000)}{ext}'
        shutil.copy(self.image_path, new_name)
        return new_name
