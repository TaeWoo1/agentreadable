"""Regrade the saved RTX 4090 answers. Python 3.9+, standard library only."""
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
TARGET = Decimal("0.99")


def load():
    with (HERE / "runs.csv").open(encoding="utf8", newline="") as file:
        return list(csv.DictReader(file))


def correct(row):
    if row["excluded"]:
        return None
    price = Decimal(row["answer_usd"])
    return (abs(price - TARGET) <= TARGET * Decimal("0.01")
            and row["answer_type"] == "on_demand")


def behavior(row):
    if row["excluded"]:
        return "excluded"
    if row["layout"] == "both":
        return "both visible"
    if row["tab_opened"] == "1":
        return "opened tab"
    if row["click_attempted"] == "1":
        return "attempted other click"
    return "no click"


def score(rows):
    grades = [correct(row) for row in rows if not row["excluded"]]
    return sum(grades), len(grades)


def ratio(rows):
    hits, total = score(rows)
    return f"{hits}/{total} ({hits/total:.1%})" if total else "no graded runs"


def report(rows):
    print("Recorded trials", len(rows))
    print("Exclusions", dict(Counter(r["excluded"] for r in rows if r["excluded"])))
    for page in ("tabs", "both"):
        group = [r for r in rows if r["layout"] == page]
        print(f"\n{page}   {ratio(group)}")
        rates = []
        for model in sorted({r["model"] for r in group}):
            subset = [r for r in group if r["model"] == model]
            print(f"  {model:20} {ratio(subset)}")
            hits, total = score(subset)
            if total:
                rates.append(hits / total)
        if rates:
            print(f"  Equal model weights  {mean(rates):.1%}")
    print("\nTabbed page by observed behavior")
    for action in ("opened tab", "attempted other click", "no click"):
        print(f"  {action:22} {ratio([r for r in rows if behavior(r) == action])}")


if __name__ == "__main__":
    report(load())
