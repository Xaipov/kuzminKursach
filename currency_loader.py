import requests
from datetime import date
from models import set_rate, get_connection

# Коды валют ЦБ РФ (названия для сопоставления)
CB_RATES_URL = "https://www.cbr-xml-daily.ru/daily_json.js"

def load_rates_from_cbr():
    """Загружает текущие курсы ЦБ и сохраняет в БД"""
    try:
        response = requests.get(CB_RATES_URL, timeout=5)
        data = response.json()
        # Сопоставление названий валют ЦБ с нашим справочником (по коду)
        conn = get_connection()
        cur = conn.execute("SELECT id, code FROM currencies")
        currencies = {row[1]: row[0] for row in cur.fetchall()}   # {'USD':1, 'EUR':2, ...}
        conn.close()

        today = date.today().isoformat()
        for code, cb_data in data['Valute'].items():
            if code in currencies:
                cid = currencies[code]
                nominal = cb_data['Nominal']          # номинал (обычно 1)
                value = cb_data['Value'] / nominal     # курс к рублю за 1 единицу
                # Устанавливаем курс покупки и продажи одинаковыми или с небольшой маржой
                # Например, покупка = курс ЦБ - 0.5%, продажа = курс ЦБ + 0.5%
                buy = round(value * 0.995, 4)
                sell = round(value * 1.005, 4)
                set_rate(cid, today, buy, sell)
        print("Курсы успешно загружены с сайта ЦБ РФ")
    except Exception as e:
        print(f"Ошибка загрузки курсов: {e}")