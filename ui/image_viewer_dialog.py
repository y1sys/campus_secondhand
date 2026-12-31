from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QScrollArea, QWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap

class ImageViewerDialog(QDialog):
    def __init__(self, image_path, parent=None):
        super().__init__(parent)
        self.setWindowTitle('图片预览')
        self.setMinimumSize(600, 500)
        self.resize(800, 600)
        self._setup_ui(image_path)

    def _setup_ui(self, image_path):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet('border: none; background: #1a1a1a;')

        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.img_label = QLabel()
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pixmap = QPixmap(image_path)
        if not pixmap.isNull():
            self.img_label.setPixmap(pixmap)
            self.img_label.setStyleSheet('background: #1a1a1a;')
        else:
            self.img_label.setText('无法加载图片')
            self.img_label.setStyleSheet('color: white; font-size: 16px; background: #1a1a1a;')

        container_layout.addWidget(self.img_label)
        scroll.setWidget(container)
        layout.addWidget(scroll)
