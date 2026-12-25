"""Анализ динамики цены на золото."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from load_data import load_data


MONTHS = ["Янв", "Фев", "Мар", "Апр", "Май", "Июн",
          "Июл", "Авг", "Сен", "Окт", "Ноя", "Дек"]


def daily_changes(prices):
    """Посчитать изменение относительно предыдущего торгового дня."""
    previous = prices[:-1]
    current = prices[1:]
    return (current - previous) / previous * 100


def average_by_month(months, changes):
    """Найти среднее изменение по модулю для каждого месяца."""
    averages = []
    for month in range(1, 13):
        values = changes[months == month]
        averages.append(np.abs(values).mean())
    return averages


def year_results(year, dates, changes):
    """Найти среднее, разброс и крайние значения за год."""
    months = set(day.month for day in dates)
    if len(months) != 12:
        raise ValueError(f"За {year} год есть данные не за все месяцы")
    near_zero = changes[np.abs(changes) <= 1]
    low = changes.argmin()
    high = changes.argmax()
    return [
        f"{year} год, {len(changes)} дней с {dates[0]:%d.%m.%Y} по {dates[-1]:%d.%m.%Y}",
        f"Среднее изменение {changes.mean():+.4f} %",
        f"Стандартное отклонение {changes.std():.4f} п. п.",
        f"В пределах от −1 % до +1 % включительно {len(near_zero)} дней",
        f"Минимум {changes[low]:.4f} % ({dates[low]:%d.%m.%Y})",
        f"Максимум {changes[high]:+.4f} % ({dates[high]:%d.%m.%Y})"
    ]


def draw_bars(path, averages, growth, fall):
    """Показать оба сравнения в одном масштабе."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4), sharey=True,
                                     width_ratios=[4, 1])
    bars = left.bar(MONTHS, averages)
    left.bar_label(bars, fmt="%.3f", fontsize=9, padding=3)
    left.set_title("Дневные изменения цены на золото по месяцам")
    left.set_xlabel("Месяц")
    left.set_ylabel("Среднее изменение по модулю, %")
    left.margins(y=0.12)
    left.set_ylim(bottom=0)

    bars = right.bar(["Рост", "Падение"], [growth, fall], color=["tab:blue", "tab:orange"])
    right.bar_label(bars, fmt="%.4f", padding=3)
    right.set_title("Рост и падение")
    right.set_xlabel("Направление")
    fig.savefig(path / "averages.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def draw_years(path, years, prices, changes):
    """Сравнить разброс изменений и движение цен за два года."""
    fig1, ax1 = plt.subplots(figsize=(9, 4))
    fig2, ax2 = plt.subplots(figsize=(9, 4))
    for year in [2001, 2025]:
        mask = years == year
        year_prices = prices[mask]
        days = np.arange(1, len(year_prices) + 1)
        ax1.scatter(days, changes[mask], s=16, alpha=0.7, label=str(year))
        ax2.plot(days, year_prices / year_prices[0] * 100, label=str(year))

    ax1.axhline(0, color="gray", linewidth=0.8)
    ax1.set_title("Дневные изменения цены на золото в 2001 и 2025 годах")
    ax1.set_xlabel("Номер торгового дня с начала года")
    ax1.set_ylabel("Изменение цены, %")
    ax1.legend()
    fig1.savefig(path / "scatter.png", dpi=160, bbox_inches="tight")
    plt.close(fig1)

    ax2.set_title("Цена золота относительно первого закрытия года")
    ax2.set_xlabel("Номер торгового дня с начала года")
    ax2.set_ylabel("Индекс цены, первый день = 100")
    ax2.legend()
    fig2.savefig(path / "prices.png", dpi=160, bbox_inches="tight")
    plt.close(fig2)


def draw_histogram(path, changes):
    """Показать распределение дневных изменений за весь период."""
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(changes, bins=60, edgecolor="white")
    ax.set_title("Распределение дневных изменений цены на золото")
    ax.set_xlabel("Изменение цены, %")
    ax.set_ylabel("Число торговых дней")
    fig.savefig(path / "histogram.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    project = Path(__file__).resolve().parent.parent
    records = load_data(project / "data" / "source.csv")
    dates = np.array([day for day, year, price in records])
    table = np.array([[year, price] for day, year, price in records])
    prices = table[:, 1]
    above_average = prices[prices > prices.mean()]

    changes = daily_changes(prices)
    # Изменение относится ко второй дате в каждой паре.
    change_dates = dates[1:]
    years = table[1:, 0]
    months = np.array([day.month for day in change_dates])
    averages = average_by_month(months, changes)
    best = np.argmax(averages)
    lowest = np.argmin(averages)

    positive = changes[changes > 0]
    negative = changes[changes < 0]
    growth = positive.mean()
    fall = np.abs(negative).mean()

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
        "",
        f"Дневных изменений {len(changes)}",
        f"Среднее изменение по модулю {np.abs(changes).mean():.4f} %",
        "Средние дневные изменения по модулю за каждый месяц"
    ]
    for i in range(12):
        report.append(f"{MONTHS[i]}  {averages[i]:.4f} %")
    report.append(f"Максимум — {MONTHS[best]} ({best + 1}-й месяц), {averages[best]:.4f} %")
    report.append(f"Минимум — {MONTHS[lowest]} ({lowest + 1}-й месяц), {averages[lowest]:.4f} %")
    report.append(f"Разница между месяцами {averages[best] - averages[lowest]:.4f} п. п.")

    deviations = {}
    for year in [2001, 2025]:
        mask = years == year
        year_changes = changes[mask]
        report.append("")
        report.extend(year_results(year, change_dates[mask], year_changes))
        deviations[year] = year_changes.std()

    difference = deviations[2025] - deviations[2001]
    report.append(f"Разность стандартных отклонений (2025 минус 2001) {difference:+.4f} п. п.")
    report.extend([
        "",
        f"Дней роста {len(positive)}, средний рост {growth:.4f} %",
        f"Дней падения {len(negative)}, среднее падение по модулю {fall:.4f} %",
        f"Дней без изменения {len(changes[changes == 0])}",
        f"Разность средних (рост минус падение по модулю) {growth - fall:+.6f} п. п."
    ])

    results = project / "results"
    charts = project / "charts"
    results.mkdir(exist_ok=True)
    charts.mkdir(exist_ok=True)
    text = "\n".join(report)
    print(text)
    with open(results / "answers.txt", "w", encoding="utf-8") as file:
        file.write(text + "\n")

    draw_bars(charts, averages, growth, fall)
    draw_years(charts, years, prices[1:], changes)
    draw_histogram(charts, changes)


if __name__ == "__main__":
    main()
