"""Job 4 in numbers: replay the between-bands orders through the new rule.   python -m tools.between_sizes

Return rates come from what really happened to orders of each size. It's an estimate, not an experiment.
"""
import csv
from collections import defaultdict

from fitbot import sizing
from fitbot.catalogue import Catalogue
from fitbot.config import DATA_DIR

catalogue = Catalogue()
seen = defaultdict(lambda: [0, 0])  # (fit note, band bought) -> [orders, returned]
for row in csv.DictReader(open(DATA_DIR / "orders.csv", encoding="utf-8")):
    product = catalogue.get(row["product_id"])
    fit = sizing.fit_for(float(row["underbust_in"]), float(row["bust_in"]))
    if not fit.between:
        continue
    bought = sizing.to_uk(row["size_bought"], product["size_system"])
    if bought in (fit.smaller_band, fit.larger_band):  # leaves out orders the old bugs got wrong
        cell = seen[product["fit_note"], "smaller" if bought == fit.smaller_band else "larger"]
        cell[0] += 1
        cell[1] += row["returned"] == "yes"

RULE = {"Runs small in the band": "larger", "Runs large in the band": "smaller"}
total = was = now = 0
for note in ("Runs small in the band", "Runs large in the band", "True to size"):
    cells = {side: seen[note, side] for side in ("smaller", "larger")}
    print(note + ": " + ", ".join(f"{side} band {r}/{n} returned ({r / n:.1%})" for side, (n, r) in cells.items()))
    if note in RULE:
        n, r = cells[RULE[note]]
        orders = sum(c[0] for c in cells.values())
        total += orders
        was += sum(c[1] for c in cells.values())
        now += orders * r / n
print(f"Where the fit note decides ({total} orders): {was / total:.1%} returned before, about {now / total:.1%} expected with the new rule")
