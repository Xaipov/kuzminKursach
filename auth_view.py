from PyQt5.QtWidgets import QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox
from PyQt5.QtCore import Qt
from database import get_connection
from utils import verify_password

class AuthView(QDialog):
    def __init__(self):
        super().__init__()
        self.user = None
        self.setWindowTitle("Аутентификация")
        self.setFixedSize(300, 200)
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Логин"))
        self.login_edit = QLineEdit()
        layout.addWidget(self.login_edit)
        layout.addWidget(QLabel("Пароль"))
        self.pass_edit = QLineEdit()
        self.pass_edit.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.pass_edit)
        self.btn = QPushButton("Вход")
        self.btn.clicked.connect(self.check_auth)
        layout.addWidget(self.btn)
        self.setLayout(layout)

    def check_auth(self):
        username = self.login_edit.text().strip()
        password = self.pass_edit.text()
        conn = get_connection()
        cur = conn.execute("SELECT id, username, password_hash, role FROM users WHERE username=?", (username,))
        user = cur.fetchone()
        conn.close()
        if user and verify_password(password, user[2]):
            self.user = {'id': user[0], 'username': user[1], 'role': user[3]}
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")