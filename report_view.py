from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem,
                             QPushButton, QDateEdit, QHBoxLayout, QFileDialog,
                             QHeaderView, QLabel, QMessageBox)
from PyQt5.QtCore import QDate, Qt
from models import get_operations
import openpyxl
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import matplotlib.pyplot as plt
from database import get_connection

TYPE_NAMES = {
    'buy': 'Покупка',
    'sell': 'Продажа',
    'conversion': 'Конверсия'
}

class ReportView(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Отчёты")
        self.resize(900, 600)
        layout = QVBoxLayout()
        self.date_from = QDateEdit(QDate.currentDate().addMonths(-1))
        self.date_to = QDateEdit(QDate.currentDate())
        layout.addWidget(QLabel("Период с:"))
        layout.addWidget(self.date_from)
        layout.addWidget(QLabel("по:"))
        layout.addWidget(self.date_to)
        btn_layout = QHBoxLayout()
        show_btn = QPushButton("Показать")
        show_btn.clicked.connect(self.show_report)
        btn_layout.addWidget(show_btn)
        export_excel_btn = QPushButton("Экспорт в Excel")
        export_excel_btn.clicked.connect(self.export_excel)
        btn_layout.addWidget(export_excel_btn)
        export_pdf_btn = QPushButton("Экспорт в PDF")
        export_pdf_btn.clicked.connect(self.export_pdf)
        btn_layout.addWidget(export_pdf_btn)
        chart_btn = QPushButton("График курсов")
        chart_btn.clicked.connect(self.show_chart)
        btn_layout.addWidget(chart_btn)
        layout.addLayout(btn_layout)
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels(["ID", "Операция", "Из", "В", "Сумма", "Результат", "Курс", "Пользователь", "Дата"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)
        self.setLayout(layout)
        self.ops_data = []

    def show_report(self):
        start = self.date_from.date().toString(Qt.ISODate)
        end = self.date_to.date().toString(Qt.ISODate)
        self.ops_data = get_operations(start, end)
        self.table.setRowCount(len(self.ops_data))
        for i, row in enumerate(self.ops_data):
            row = list(row)                     # преобразуем кортеж в список для изменения
            if row[1] in TYPE_NAMES:            # row[1] – столбец «Тип»
                row[1] = TYPE_NAMES[row[1]]
            for j, val in enumerate(row):
                self.table.setItem(i, j, QTableWidgetItem(str(val)))

    def export_excel(self):
        if not self.ops_data:
            self.show_report()
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить Excel", "", "Excel files (*.xlsx)")
        if not path:
            return
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Операции"
        ws.append(["ID", "Операция", "Валюта от", "Валюта к", "Сумма", "Результат", "Курс", "Пользователь", "Дата"])
        for row in self.ops_data:
            ws.append(row)
        wb.save(path)

    def export_pdf(self):
        if not self.ops_data:
            self.show_report()
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить PDF", "", "PDF files (*.pdf)")
        if not path:
            return
        c = canvas.Canvas(path, pagesize=A4)
        c.setFont("Helvetica", 12)
        c.drawString(100, 800, "Кассовый журнал")
        y = 780
        for row in self.ops_data:
            line = f"{row[0]} {row[1]} {row[2]}->{row[3]} Сумма:{row[4]} Результат:{row[5]} Курс:{row[6]} {row[7]} {row[8]}"
            c.drawString(30, y, line)
            y -= 20
            if y < 50:
                c.showPage()
                y = 800
        c.save()

    def show_chart(self):
        conn = get_connection()
        cur = conn.execute("SELECT date, buy, sell FROM rates WHERE currency_id=2 ORDER BY date")
        rows = cur.fetchall()
        conn.close()
        if not rows:
            QMessageBox.information(self, "Инфо", "Нет данных для графика")
            return
        dates = [r[0] for r in rows]
        buy = [r[1] for r in rows]
        sell = [r[2] for r in rows]
        plt.figure(figsize=(8,4))
        plt.plot(dates, buy, label='Покупка')
        plt.plot(dates, sell, label='Продажа')
        plt.legend()
        plt.title("Динамика курса USD")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()