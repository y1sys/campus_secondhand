from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QTextEdit, QFileDialog, QMessageBox,
    QDoubleSpinBox, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap
from models.item import Item
from models.category import Category
import shutil
import os

class PublishPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.current_user = user
        self.edit_item_id = None
        self.image_path = ''
        self._setup_ui()
        self.load_categories()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(15)

        self.title_label = QLabel('发布商品')
        self.title_label.setFont(QFont('微软雅黑', 16, QFont.Weight.Bold))
        self.title_label.setStyleSheet('color: #303133;')
        layout.addWidget(self.title_label)

        # 表单区域
        form = QFrame()
        form.setStyleSheet('background: white; border-radius: 10px; padding: 20px;')
        form_layout = QVBoxLayout(form)
        form_layout.setSpacing(12)

        # 名称
        row1 = QHBoxLayout()
        row1.addWidget(QLabel('物品名称:'))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText('请输入物品名称（不超过50字）')
        row1.addWidget(self.title_input)
        form_layout.addLayout(row1)

        # 分类和价格
        row2 = QHBoxLayout()
        row2.addWidget(QLabel('物品分类:'))
        self.category_combo = QComboBox()
        row2.addWidget(self.category_combo)
        row2.addWidget(QLabel('价格(元):'))
        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0, 99999)
        self.price_input.setDecimals(2)
        self.price_input.setValue(0)
        row2.addWidget(self.price_input)
        row2.addStretch()
        form_layout.addLayout(row2)

        # 新旧程度
        row3 = QHBoxLayout()
        row3.addWidget(QLabel('新旧程度:'))
        self.condition_combo = QComboBox()
        self.condition_combo.addItems(['全新', '九成新', '八成新', '七成新', '六成新', '旧'])
        row3.addWidget(self.condition_combo)
        row3.addStretch()
        form_layout.addLayout(row3)

        # 描述
        row4 = QHBoxLayout()
        row4.addWidget(QLabel('详细描述:'))
        row4.addStretch()
        form_layout.addLayout(row4)
        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText('请描述物品的品牌、规格、使用情况等（不超过500字）')
        self.desc_input.setMaximumHeight(120)
        form_layout.addWidget(self.desc_input)

        # 图片上传
        row5 = QHBoxLayout()
        self.img_preview = QLabel('暂无图片')
        self.img_preview.setFixedSize(200, 150)
        self.img_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_preview.setStyleSheet('background: #f5f7fa; border: 1px dashed #dcdfe6; color: #909399;')
        row5.addWidget(self.img_preview)

        btn_upload = QPushButton('📷 选择图片')
        btn_upload.setToolTip('点击选择本地图片文件作为商品展示图')
        btn_upload.setStyleSheet('''
            QPushButton {
                padding: 8px 16px;
                border-radius: 4px;
                background-color: #909399;
                color: white;
                border: 1px solid #909399;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #a6a9ad;
                border: 1px solid #a6a9ad;
            }
        ''')
        btn_upload.clicked.connect(self._choose_image)
        row5.addWidget(btn_upload)
        row5.addStretch()
        form_layout.addLayout(row5)

        layout.addWidget(form)

        # 按钮
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.btn_publish = QPushButton('✅ 立即发布')
        self.btn_publish.setToolTip('将商品信息发布到平台')
        self.btn_publish.setStyleSheet('''
            QPushButton {
                padding: 10px 24px;
                border-radius: 4px;
                background-color: #67c23a;
                color: white;
                border: 1px solid #67c23a;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #85ce61;
                border: 1px solid #85ce61;
            }
        ''')
        self.btn_publish.clicked.connect(self._publish)
        btn_row.addWidget(self.btn_publish)

        self.btn_draft = QPushButton('💾 保存草稿')
        self.btn_draft.setToolTip('将当前填写的内容保存为草稿（演示功能）')
        self.btn_draft.setStyleSheet('''
            QPushButton {
                padding: 10px 24px;
                border-radius: 4px;
                background-color: #e6a23c;
                color: white;
                border: 1px solid #e6a23c;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #ebb563;
                border: 1px solid #ebb563;
            }
        ''')
        self.btn_draft.clicked.connect(self._save_draft)
        btn_row.addWidget(self.btn_draft)

        self.btn_clear = QPushButton('🔄 清空')
        self.btn_clear.setToolTip('清空当前填写的所有内容')
        self.btn_clear.setStyleSheet('''
            QPushButton {
                padding: 10px 24px;
                border-radius: 4px;
                background-color: #f56c6c;
                color: white;
                border: 1px solid #f56c6c;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #f78989;
                border: 1px solid #f78989;
            }
        ''')
        self.btn_clear.clicked.connect(self._clear)
        btn_row.addWidget(self.btn_clear)
        layout.addLayout(btn_row)
        layout.addStretch()

    def load_categories(self):
        self.category_combo.clear()
        cats = Category.get_all()
        for cat in cats:
            self.category_combo.addItem(cat.categoryName, cat.categoryId)

    def _choose_image(self):
        path, _ = QFileDialog.getOpenFileName(self, '选择图片', '', 'Images (*.png *.jpg *.jpeg *.bmp)')
        if path:
            self.image_path = path
            pixmap = QPixmap(path).scaled(200, 150, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.img_preview.setPixmap(pixmap)
            self.img_preview.setStyleSheet('background: white; border: 1px solid #dcdfe6;')

    def _publish(self):
        item_data = {
            'title': self.title_input.text().strip(),
            'price': self.price_input.value(),
            'condition': self.condition_combo.currentText(),
            'description': self.desc_input.toPlainText().strip(),
            'imagePath': self._copy_image(),
            'ownerId': self.current_user.userId,
            'categoryId': self.category_combo.currentData(),
        }
        item, msg = Item.create(item_data)
        if item:
            QMessageBox.information(self, '成功', msg)
            self._clear()
        else:
            QMessageBox.warning(self, '失败', msg)

    def _save_draft(self):
        QMessageBox.information(self, '提示', '草稿功能已保存到本地（演示）')

    def _clear(self):
        self.title_input.clear()
        self.price_input.setValue(0)
        self.condition_combo.setCurrentIndex(0)
        self.desc_input.clear()
        self.image_path = ''
        self.img_preview.clear()
        self.img_preview.setText('暂无图片')
        self.img_preview.setStyleSheet('background: #f5f7fa; border: 1px dashed #dcdfe6; color: #909399;')
        self.category_combo.setCurrentIndex(0)

    def _copy_image(self):
        if not self.image_path:
            return ''
        img_dir = 'images'
        if not os.path.exists(img_dir):
            os.makedirs(img_dir)
        ext = os.path.splitext(self.image_path)[1]
        import time
        new_name = f'{img_dir}/img_{int(time.time()*1000)}{ext}'
        shutil.copy(self.image_path, new_name)
        return new_name
