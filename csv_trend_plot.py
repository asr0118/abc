import csv
from pathlib import Path

import matplotlib.pyplot as plt


def read_csv_data(csv_path: str):
    dates = []
    values = []

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if "date" not in reader.fieldnames or "sales" not in reader.fieldnames:
            raise ValueError("CSV에 'date'와 'sales' 열이 필요합니다.")

        for row in reader:
            date = row.get("date", "").strip()
            sales_raw = row.get("sales", "").strip()
            if not date or not sales_raw:
                continue
            try:
                sales = float(sales_raw)
            except ValueError:
                continue

            dates.append(date)
            values.append(sales)

    if not dates:
        raise ValueError("그래프로 그릴 유효한 데이터가 없습니다.")

    return dates, values


def plot_trend(dates, values, output_path: str):
    plt.figure(figsize=(10, 5))
    plt.plot(dates, values, marker="o", linewidth=2)
    plt.title("월별 매출 추이")
    plt.xlabel("월")
    plt.ylabel("매출")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.xticks(rotation=45)

    for x, y in zip(dates, values):
        plt.text(x, y, f"{y:g}", ha="center", va="bottom", fontsize=8)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def main():
    csv_path = "sample_sales.csv"
    output_path = "trend_graph.png"

    if not Path(csv_path).exists():
        raise FileNotFoundError(f"CSV 파일을 찾을 수 없습니다: {csv_path}")

    dates, values = read_csv_data(csv_path)
    plot_trend(dates, values, output_path)
    print(f"그래프 생성 완료: {output_path}")


if __name__ == "__main__":
    main()