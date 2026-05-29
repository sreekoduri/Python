from pymongo import MongoClient
from datetime import datetime
from collections import defaultdict
import pandas as pd

# 🔗 1. CONNECT TO MONGODB
client = MongoClient("mongodb+srv://mbatch:L1YhvAf9dkRV42VC@cluster0.s9mclzr.mongodb.net/admin")
db = client["ManaKiranaDevelopment_backup"]
orders_collection = db["orders"]

# 📅 2. SELECT MONTH (CHANGE AS NEEDED)
year = 2026
month = 3

start_date = datetime(2026, 3, 1)
end_date = datetime(2026, 3, 27)  # next day

orders = orders_collection.find({
    "date": {
        "$gte": start_date,
        "$lt": end_date
    }
})

# 📦 3. FETCH ORDERS FROM DB
orders = orders_collection.find({
    "date": {"$gte": start_date, "$lt": end_date}
})

# 📊 4. PROCESS DATA
report = defaultdict(lambda: {"cash": 0, "upi": 0, "orders": 0})

for order in orders:
    date_str = order["date"].strftime("%d-%m-%Y")
    
    payment_mode = order.get("paymentMode", "").lower()
    amount = order.get("amount", 0)

    if payment_mode == "cash":
        report[date_str]["cash"] += amount
    elif payment_mode == "upi":
        report[date_str]["upi"] += amount

    report[date_str]["orders"] += 1

# 📋 5. PREPARE FINAL DATA
final_data = []

for date in sorted(report.keys(), key=lambda x: datetime.strptime(x, "%d-%m-%Y")):
    cash = report[date]["cash"]
    upi = report[date]["upi"]
    orders_count = report[date]["orders"]
    total = cash + upi

    final_data.append({
        "Date": date,
        "Cash": cash,
        "UPI": upi,
        "Orders": orders_count,
        "Total": total
    })

# 📊 6. CONVERT TO DATAFRAME (USING PANDAS)
df = pd.DataFrame(final_data)

# 🖨️ 7. PRINT REPORT
print("\n📅 DAILY SALES REPORT\n")
print(df)
print(df.columns)
# 📈 8. MONTHLY SUMMARY
total_cash = df["Cash"].sum()
total_upi = df["UPI"].sum()
total_orders = df["Orders"].sum()
grand_total = df["Total"].sum()

print("\n📊 MONTHLY SUMMARY\n")
print(f"Total Cash: {total_cash}")
print(f"Total UPI: {total_upi}")
print(f"Total Orders: {total_orders}")
print(f"Grand Total: {grand_total}")

# 📁 9. EXPORT TO EXCEL (OPTIONAL)
file_name = f"sales_report_{month}_{year}.xlsx"
df.to_excel(file_name, index=False)

print(f"\n✅ Excel file saved as {file_name}")