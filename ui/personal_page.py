from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QFormLayout, QSizePolicy
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from models.user import User
from services.search_service import SearchService
from models.item import Item
import hashlib

class PersonalPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.current_user = user
        self._setup_ui()
        self.load_my_items()
        self._set_editable(False)

    def showEvent(self, event):
        """每次切换到个人中心时自动刷新数据"""
        super().showEvent(event)
        self.load_my_items()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        title = QLabel('👤 个人中心')
        title.setFont(QFont('微软雅黑', 16, QFont.Weight.Bold))
        layout.addWidget(title)

        # 信息编辑区
        info_frame = QFrame()
        info_frame.setStyleSheet('background: white; border-radius: 10px; padding: 15px;')
        info_layout = QVBoxLayout(info_frame)

        # 使用 QFormLayout 实现标签和输入框对齐
        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)

        self.id_label = QLabel(self.current_user.studentId)
        self.id_label.setStyleSheet('color: #606266; font-weight: bold; padding: 6px 0;')
        form.addRow('学号/工号:', self.id_label)

        self.name_input = QLineEdit(self.current_user.userName)
        self.name_input.setPlaceholderText('请输入真实姓名')
        form.addRow('真实姓名:', self.name_input)

        self.contact_input = QLineEdit(self.current_user.contact or '')
        self.contact_input.setPlaceholderText('手机或邮箱')
        form.addRow('联系方式:', self.contact_input)

        self.old_pwd_input = QLineEdit()
        self.old_pwd_input.setPlaceholderText('修改信息需验证当前密码')
        self.old_pwd_input.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow('当前密码:', self.old_pwd_input)

        self.pwd_input = QLineEdit()
        self.pwd_input.setPlaceholderText('留空表示不修改密码')
        self.pwd_input.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow('新密码:', self.pwd_input)

        info_layout.addLayout(form)

        # 按钮行
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.btn_edit = QPushButton('✏️ 修改信息')
        self.btn_edit.setToolTip('点击解锁输入框，允许修改个人信息')
        self.btn_edit.setStyleSheet('''
            QPushButton {
                padding: 8px 20px;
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
        self.btn_edit.clicked.connect(self._enable_edit)
        btn_row.addWidget(self.btn_edit)

        self.btn_save = QPushButton('💾 保存修改')
        self.btn_save.setToolTip('保存修改后的个人信息')
        self.btn_save.setStyleSheet('''
            QPushButton {
                padding: 8px 20px;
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
        self.btn_save.clicked.connect(self._save_info)
        btn_row.addWidget(self.btn_save)

        self.btn_cancel = QPushButton('❌ 取消')
        self.btn_cancel.setToolTip('取消修改并恢复原始信息')
        self.btn_cancel.setStyleSheet('''
            QPushButton {
                padding: 8px 20px;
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
        self.btn_cancel.clicked.connect(self._cancel_edit)
        btn_row.addWidget(self.btn_cancel)
        btn_row.addStretch()

        info_layout.addLayout(btn_row)
        layout.addWidget(info_frame)

        # 我的发布
        pub_title = QLabel('📦 我发布的商品')
        pub_title.setFont(QFont('微软雅黑', 14, QFont.Weight.Bold))
        layout.addWidget(pub_title)

        self.my_table = QTableWidget()
        self.my_table.setColumnCount(6)
        self.my_table.setHorizontalHeaderLabels(['标题', '价格', '新旧', '状态', '发布时间', '操作'])
        self.my_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.my_table.setStyleSheet('''
            QTableWidget {
                background: white;
                border: 1px solid #ebeef5;
                border-radius: 6px;
            }
            QHeaderView::section {
                background: #f5f7fa;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        ''')
        layout.addWidget(self.my_table)
        layout.addStretch()

    def _set_editable(self, editable):
        """设置输入框是否可编辑"""
        self.name_input.setEnabled(editable)
        self.contact_input.setEnabled(editable)
        self.old_pwd_input.setEnabled(editable)
        self.pwd_input.setEnabled(editable)

        if not editable:
            # 不可编辑时的样式
            disabled_style = '''
                QLineEdit {
                    background: #f5f7fa;
                    color: #909399;
                    border: 1px solid #e4e7ed;
                    padding: 6px;
                    border-radius: 4px;
                }
            '''
            self.name_input.setStyleSheet(disabled_style)
            self.contact_input.setStyleSheet(disabled_style)
            self.old_pwd_input.setStyleSheet(disabled_style)
            self.pwd_input.setStyleSheet(disabled_style)
            self.btn_edit.setVisible(True)
            self.btn_save.setVisible(False)
            self.btn_cancel.setVisible(False)
        else:
            # 可编辑时的样式
            enabled_style = '''
                QLineEdit {
                    background: white;
                    color: #303133;
                    border: 1px solid #dcdfe6;
                    padding: 6px;
                    border-radius: 4px;
                }
                QLineEdit:focus {
                    border: 1px solid #409eff;
                }
            '''
            self.name_input.setStyleSheet(enabled_style)
            self.contact_input.setStyleSheet(enabled_style)
            self.old_pwd_input.setStyleSheet(enabled_style)
            self.pwd_input.setStyleSheet(enabled_style)
            self.btn_edit.setVisible(False)
            self.btn_save.setVisible(True)
            self.btn_cancel.setVisible(True)

    def _enable_edit(self):
        self._set_editable(True)

    def _cancel_edit(self):
        self.name_input.setText(self.current_user.userName)
        self.contact_input.setText(self.current_user.contact or '')
        self.old_pwd_input.clear()
        self.pwd_input.clear()
        self._set_editable(False)

    def load_my_items(self):
        # 先彻底清除所有旧的 cell widget，防止残留导致显示异常
        old_rows = self.my_table.rowCount()
        for row in range(old_rows):
            w = self.my_table.cellWidget(row, 5)
            if w:
                w.deleteLater()
                self.my_table.removeCellWidget(row, 5)
        self.my_table.clearContents()

        items = SearchService.get_items_by_user(self.current_user.userId)
        self.my_table.setRowCount(len(items))
        # 增加行高，确保按钮能完整显示
        self.my_table.verticalHeader().setDefaultSectionSize(44)
        self.my_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)

        btn_font = QFont('Microsoft YaHei', 10)

        for i, item in enumerate(items):
            self.my_table.setItem(i, 0, QTableWidgetItem(item.title))
            self.my_table.setItem(i, 1, QTableWidgetItem(f'{item.price:.2f}'))
            self.my_table.setItem(i, 2, QTableWidgetItem(item.condition))
            self.my_table.setItem(i, 3, QTableWidgetItem(item.status))
            self.my_table.setItem(i, 4, QTableWidgetItem(str(item.publishTime)[:16]))

            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(2, 2, 2, 2)
            btn_layout.setSpacing(5)

            # 编辑按钮
            btn_edit = QPushButton('编辑')
            btn_edit.setFont(btn_font)
            btn_edit.setMinimumSize(46, 28)
            btn_edit.setToolTip('修改该商品的信息')
            btn_edit.setStyleSheet('''
                QPushButton {
                    padding: 4px 10px;
                    font-size: 12px;
                    background-color: #409eff;
                    color: white;
                    border: 1px solid #409eff;
                    border-radius: 4px;
                    font-family: "Microsoft YaHei", "SimHei", sans-serif;
                }
                QPushButton:hover {
                    background-color: #66b1ff;
                    border: 1px solid #66b1ff;
                }
            ''')
            btn_edit.clicked.connect(lambda checked, iid=item.itemId: self._edit_item(iid))
            btn_layout.addWidget(btn_edit)

            if item.status == '在售':
                btn_down = QPushButton('下架')
                btn_down.setFont(btn_font)
                btn_down.setMinimumSize(46, 28)
                btn_down.setToolTip('将该商品下架，其他人将无法查看')
                btn_down.setStyleSheet('''
                    QPushButton {
                        padding: 4px 10px;
                        font-size: 12px;
                        background-color: #e6a23c;
                        color: white;
                        border: 1px solid #e6a23c;
                        border-radius: 4px;
                        font-family: "Microsoft YaHei", "SimHei", sans-serif;
                    }
                    QPushButton:hover {
                        background-color: #ebb563;
                        border: 1px solid #ebb563;
                    }
                ''')
                btn_down.clicked.connect(lambda checked, iid=item.itemId: self._down_item(iid))
                btn_layout.addWidget(btn_down)
            elif item.status == '已下架':
                btn_up = QPushButton('上架')
                btn_up.setFont(btn_font)
                btn_up.setMinimumSize(46, 28)
                btn_up.setToolTip('将该商品重新上架')
                btn_up.setStyleSheet('''
                    QPushButton {
                        padding: 4px 10px;
                        font-size: 12px;
                        background-color: #67c23a;
                        color: white;
                        border: 1px solid #67c23a;
                        border-radius: 4px;
                        font-family: "Microsoft YaHei", "SimHei", sans-serif;
                    }
                    QPushButton:hover {
                        background-color: #85ce61;
                        border: 1px solid #85ce61;
                    }
                ''')
                btn_up.clicked.connect(lambda checked, iid=item.itemId: self._up_item(iid))
                btn_layout.addWidget(btn_up)

            btn_del = QPushButton('删除')
            btn_del.setFont(btn_font)
            btn_del.setMinimumSize(46, 28)
            btn_del.setToolTip('永久删除该商品')
            btn_del.setStyleSheet('''
                QPushButton {
                    padding: 4px 10px;
                    font-size: 12px;
                    background-color: #f56c6c;
                    color: white;
                    border: 1px solid #f56c6c;
                    border-radius: 4px;
                    font-family: "Microsoft YaHei", "SimHei", sans-serif;
                }
                QPushButton:hover {
                    background-color: #f78989;
                    border: 1px solid #f78989;
                }
            ''')
            btn_del.clicked.connect(lambda checked, iid=item.itemId: self._delete_item(iid))
            btn_layout.addWidget(btn_del)
            btn_layout.addStretch()

            self.my_table.setCellWidget(i, 5, btn_widget)

    def _save_info(self):
        name = self.name_input.text().strip()
        contact = self.contact_input.text().strip()
        old_pwd = self.old_pwd_input.text().strip()
        new_pwd = self.pwd_input.text().strip()

        if not name:
            QMessageBox.warning(self, '提示', '真实姓名不能为空')
            return

        # 必须验证当前密码才能修改信息
        if not old_pwd:
            QMessageBox.warning(self, '提示', '请输入当前密码以验证身份')
            return

        if hashlib.sha256(old_pwd.encode()).hexdigest() != self.current_user.password:
            QMessageBox.warning(self, '验证失败', '当前密码错误，无法修改个人信息')
            return

        ok = self.current_user.update_info(
            userName=name,
            contact=contact,
            password=new_pwd if new_pwd else None
        )
        if ok:
            QMessageBox.information(self, '成功', '个人信息已更新')
            self.old_pwd_input.clear()
            self.pwd_input.clear()
            self._set_editable(False)
        else:
            QMessageBox.warning(self, '失败', '更新失败，请重试')

    def _edit_item(self, itemId):
        from ui.edit_item_dialog import EditItemDialog
        dialog = EditItemDialog(itemId, self.current_user)
        if dialog.exec() == 1:
            self.load_my_items()

    def _down_item(self, itemId):
        from dao.item_dao import ItemDao
        ItemDao().update_status(itemId, '已下架')
        self.load_my_items()

    def _up_item(self, itemId):
        from dao.item_dao import ItemDao
        ItemDao().update_status(itemId, '在售')
        self.load_my_items()

    def _delete_item(self, itemId):
        reply = QMessageBox.question(self, '确认', '确定删除该商品？此操作不可恢复。',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            Item.remove(itemId)
            self.load_my_items()
