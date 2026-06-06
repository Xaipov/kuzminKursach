from PyQt5.QtWidgets import QDialog, QComboBox, QLineEdit, QFormLayout, QDialogButtonBox, QMessageBox
from models import get_all_currencies, set_rate
from datetime import date

class RateDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Установка курса валюты")
        layout = QFormLayout()
        self.currency_combo = QComboBox()
        # Исключаем RUB из списка доступных валют для курса
        self.currencies = get_all_currencies(exclude_rub=True)
        for cid, code, name in self.currencies:
            self.currency_combo.addItem(f"{code} — {name}", cid)
        layout.addRow("Валюта:", self.currency_combo)
        self.buy_edit = QLineEdit()
        self.sell_edit = QLineEdit()
        layout.addRow("Курс покупки:", self.buy_edit)
        layout.addRow("Курс продажи:", self.sell_edit)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        self.setLayout(layout)

    def accept(self):
        try:
            cid = self.currency_combo.currentData()
            buy = float(self.buy_edit.text())
            sell = float(self.sell_edit.text())
            if buy <= 0 or sell <= 0:
                raise ValueError
            today = date.today().isoformat()
            set_rate(cid, today, buy, sell)
            super().accept()
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Введите корректные числовые значения курсов")