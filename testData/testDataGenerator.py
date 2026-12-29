import csv, json, os, random, shutil
from datetime import datetime, timedelta
import pandas as pd

BASE = "/Volumes/workspace/telecom/landing"
random.seed(42)
DAY = datetime(2026, 12, 28)
fmt = "%Y-%m-%d %H:%M:%S"

def path(folder, name):
    os.makedirs(f"{BASE}/{folder}", exist_ok=True)
    return f"{BASE}/{folder}/{name}"

def write_csv(folder, name, rows):
    with open(path(folder, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(folder, name, len(rows))

# tariff plans (Excel)
plans = pd.DataFrame({"plan_id": ["P1", "P2", "P3"], "rate_per_min": [1.0, 0.8, 0.5]})
plans.to_excel("/tmp/plans.xlsx", index=False)
shutil.copy("/tmp/plans.xlsx", path("plans", "plans.xlsx"))

# towers (XML)
towers = [f"TWR{i:03}" for i in range(1, 51)]
with open(path("towers", "towers.xml"), "w") as f:
    f.write("<towers>\n")
    for t in towers:
        f.write(f"  <tower><tower_id>{t}</tower_id><city>"
                f"{random.choice(['Bengaluru','Chennai','Coimbatore'])}</city>"
                f"<technology>{random.choice(['4G','5G'])}</technology></tower>\n")
    f.write("</towers>\n")

# customers (CSV)
customers = [{"customer_id": f"C{i:04}", "msisdn": f"90000{i:05}",
              "plan_id": random.choice(["P1", "P2", "P3"]),
              "sim_status": "inactive" if i <= 10 else "active"}
             for i in range(1, 1001)]
write_csv("customers", "customers.csv", customers)
active = [c["msisdn"] for c in customers[10:]]

# call detail records
calls = []
def call(src, dst, start, secs, tower, status="completed"):
    calls.append({"call_id": f"CALL{len(calls)+1:07}", "msisdn": src,
                  "called_number": dst, "start_time": start.strftime(fmt),
                  "duration_sec": secs, "tower_id": tower, "status": status})

for d in (0, 1):
    for _ in range(10000):
        t = random.choice(towers)
        drop = 0.20 if t in towers[:3] else 0.02          # 3 bad towers
        call(random.choice(active), random.choice(active),
             DAY + timedelta(days=d, seconds=random.randrange(86400)),
             random.randint(10, 900), t,
             "dropped" if random.random() < drop else "completed")

for src in active[:3]:                                     # SIM-box pattern
    for _ in range(150):
        call(src, f"80000{random.randrange(99999):05}",
             DAY + timedelta(hours=10, seconds=random.randrange(3600)),
             random.randint(5, 20), "TWR010")
for c in customers[:5]:                                    # inactive SIM usage
    call(c["msisdn"], active[0], DAY + timedelta(hours=12), 120, "TWR005")

day = lambda r: r["start_time"][:10]
day1 = [r for r in calls if day(r) == "2026-12-28"]
day2 = [r for r in calls if day(r) == "2026-12-29"]
late = day1[-100:]                                         # arrive a day late
day1 = day1[:-100]
bad = [dict(day1[0], call_id="BAD001", msisdn=""),
       dict(day1[1], call_id="BAD002", duration_sec=-50)]
write_csv("cdr", "cdr_2026-12-28.csv", day1 + day1[:50] + bad)   # 50 duplicates
write_csv("cdr", "cdr_2026-12-29.csv", day2 + late)

# billing: some customers are under-billed
rate = dict(zip(plans.plan_id, plans.rate_per_min))
mins = {}
for r in calls:
    mins[r["msisdn"]] = mins.get(r["msisdn"], 0) + r["duration_sec"] / 60
billing = []
for i, c in enumerate(customers):
    amount = mins.get(c["msisdn"], 0) * rate[c["plan_id"]]
    if i % 20 == 0:
        amount *= 0.8
    billing.append({"msisdn": c["msisdn"], "billed_amount": round(amount, 2)})
write_csv("billing", "billing.csv", billing)

# complaints (JSON lines, standing in for an API response)
with open(path("complaints", "complaints.json"), "w") as f:
    for i in range(1, 301):
        f.write(json.dumps({
            "complaint_id": f"CMP{i:04}", "msisdn": random.choice(active),
            "category": random.choice(["call_drop", "billing", "slow_data"]),
            "created_at": (DAY + timedelta(minutes=random.randrange(2880))).strftime(fmt)
        }) + "\n")
print("Done")