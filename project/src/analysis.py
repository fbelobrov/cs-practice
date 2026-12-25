"""Анализ динамики цены на золото."""

from pathlib import Path

import numpy as np

from load_data import load_data


def main():
    project = Path(__file__).resolve().parent.parent
    records = load_data(project / "data" / "source.csv")
    dates = np.array([day for day, year, price in records])
    table = np.array([[year, price] for day, year, price in records])
    prices = table[:, 1]
    above_average = prices[prices > prices.mean()]

    report = [
        f"Строк без заголовка {len(records)}",
        f"Период с {dates[0]:%d.%m.%Y} по {dates[-1]:%d.%m.%Y}",
        f"Форма массива цен {prices.shape}",
        f"Средняя цена закрытия {prices.mean():.2f} долл. за тройскую унцию",
        f"Максимальная цена закрытия {prices.max():.2f} долл. за тройскую унцию",
        f"Цен выше среднего {len(above_average)}",
        f"Форма таблицы «год, цена» — {table.shape}",
        "Первые три строки и два столбца",
        str(table[:3, :2]),
    ]

    results = project / "results"
    results.mkdir(exist_ok=True)
    text = "\n".join(report)
    print(text)
    with open(results / "answers.txt", "w", encoding="utf-8") as file:
        file.write(text + "\n")


if __name__ == "__main__":
    main()
