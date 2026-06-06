from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QHBoxLayout, QComboBox, QMessageBox, QInputDialog
from models import get_users, add_user, update_user_role, delete_user
from utils import hash_password

class AdminDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Управление пользователями")
        self.resize(500, 400)
        layout = QVBoxLayout()
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Логин", "Роль"])
        layout.addWidget(self.table)
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Добавить")
        add_btn.clicked.connect(self.add_user)
        edit_btn = QPushButton("Изменить роль")
        edit_btn.clicked.connect(self.edit_user)
        del_btn = QPushButton("Удалить")
        del_btn.clicked.connect(self.delete_user)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(del_btn)
        layout.addLayout(btn_layout)
        self.setLayout(layout)
        self.refresh()

    def refresh(self):
        users = get_users()
        self.table.setRowCount(len(users))
        for i, (uid, username, role) in enumerate(users):
            self.table.setItem(i, 0, QTableWidgetItem(str(uid)))
            self.table.setItem(i, 1, QTableWidgetItem(username))
            self.table.setItem(i, 2, QTableWidgetItem(role))

    def add_user(self):
        username, ok = QInputDialog.getText(self, "Добавить", "Логин:")
        if ok and username:
            password, ok = QInputDialog.getText(self, "Добавить", "Пароль:")
            if ok and password:
                role, ok = QInputDialog.getItem(self, "Роль", "Выберите роль:", ["cashier", "admin"], 0, False)
                if ok:
                    if add_user(username, hash_password(password), role):
                        self.refresh()
                    else:
                        QMessageBox.warning(self, "Ошибка", "Пользователь с таким именем существует")

    def edit_user(self):
        row = self.table.currentRow()
        if row < 0:
            return
        uid = int(self.table.item(row, 0).text())
        role, ok = QInputDialog.getItem(self, "Роль", "Новая роль:", ["cashier", "admin"], 0, False)
        if ok:
            update_user_role(uid, role)
            self.refresh()

    def delete_user(self):
        row = self.table.currentRow()
        if row < 0:
            return
        uid = int(self.table.item(row, 0).text())
        confirm = QMessageBox.question(self, "Подтверждение", "Удалить пользователя?",
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            delete_user(uid)
            self.refresh()