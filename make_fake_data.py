# make_fake_data.py
# Makes FAKE NAAD Mix data (no real customers), so the project is safe to put on GitHub.
# Run it once:  python make_fake_data.py
# It creates 3 CSV files in the "data" folder.

import csv
import os
import random
from datetime import date, timedelta

random.seed(42)  # same "random" data every time you run it

os.makedirs("data", exist_ok=True)

first_names = ["Raj", "Sam", "Lisa", "Arjun", "Mia", "Noor", "Leo", "Ana", "Omar", "Zoe",
               "Kai", "Ivy", "Dev", "Ella", "Max", "Sara", "Jay", "Nina", "Tom", "Ava"]
countries = ["Canada", "USA", "UK", "India", "Germany", "Brazil", "Australia"]
plans = ["Free", "Creator", "Pro", "Studio"]
plan_price = {"Creator": 7.99, "Pro": 14.99, "Studio": 29.99}
tools = ["Mix", "Master", "AI Split", "Autotune", "Vocal Cleaner", "Key & BPM"]
tool_cost = {"Mix": 2, "Master": 3, "AI Split": 0, "Autotune": 1, "Vocal Cleaner": 2, "Key & BPM": 0}

start = date(2026, 11, 1)

# ---------- customers ----------
customers = []
for i in range(1, 61):
    customers.append({
        "customer_id": i,
        "name": f"{random.choice(first_names)} {chr(65 + i % 26)}.",
        "country": random.choice(countries),
        "plan": random.choices(plans, weights=[60, 15, 18, 7])[0],
        "signup_date": (start + timedelta(days=random.randint(0, 55))).isoformat(),
        "credits": random.randint(0, 300),
    })

with open("data/customers.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=customers[0].keys())
    writer.writeheader()
    writer.writerows(customers)

# ---------- payments (one per paid customer per month) ----------
payments = []
payment_id = 1
for c in customers:
    if c["plan"] == "Free":
        continue
    for month_start in [date(2026, 11, 1), date(2026, 12, 1)]:
        signup = date.fromisoformat(c["signup_date"])
        if signup <= month_start + timedelta(days=27):
            pay_day = max(signup, month_start)
            payments.append({
                "payment_id": payment_id,
                "customer_id": c["customer_id"],
                "date": pay_day.isoformat(),
                "amount": plan_price[c["plan"]],
                "plan": c["plan"],
            })
            payment_id += 1

with open("data/payments.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=payments[0].keys())
    writer.writeheader()
    writer.writerows(payments)

# ---------- tool usage ----------
usage = []
for usage_id in range(1, 401):
    c = random.choice(customers)
    tool = random.choices(tools, weights=[30, 15, 25, 15, 10, 5])[0]
    signup = date.fromisoformat(c["signup_date"])
    day = signup + timedelta(days=random.randint(0, 10))
    usage.append({
        "usage_id": usage_id,
        "customer_id": c["customer_id"],
        "date": day.isoformat(),
        "tool": tool,
        "credits_used": tool_cost[tool],
    })

with open("data/tool_usage.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=usage[0].keys())
    writer.writeheader()
    writer.writerows(usage)

print(f"Made {len(customers)} customers, {len(payments)} payments, {len(usage)} tool uses (all fake).")
