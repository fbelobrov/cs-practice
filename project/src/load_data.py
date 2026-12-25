"""Чтение дневных цен на золото."""

import csv
from datetime import date
from math import isfinite


def load_data(path):
    """Проверить даты и цены, вернуть записи по порядку дат."""
    records = []
    dates = set()
    with open(path, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            if not row["date"] or not row["gold_close"]:
                raise ValueError("Пропущена дата или цена закрытия")

            day = date.fromisoformat(row["date"])
            year = int(row["year"])
            price = float(row["gold_close"])
            if day in dates:
                raise ValueError(f"Дата {day} повторяется")
            if day.year != year:
                raise ValueError(f"Год не совпадает с датой {day}")
            if not isfinite(price) or price <= 0:
                raise ValueError(f"Неверная цена за {day}")
            dates.add(day)
            records.append((day, year, price))

    records.sort()
    return records
