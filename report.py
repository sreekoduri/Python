import pandas as pd
import json

# Load MongoDB exported JSON
with open("ManaKiranaDB_25_03.orders.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Convert to DataFrame
df = pd.DataFrame(data)

# Extract date safely
def extract_date(x):
    if isinstance(x, dict) and 'date' in x:
        return x['date']
    elif isinstance(x, str):
        return x
    else:
        return None

df['date'] = df['_id'].apply(extract_date)
df = df.dropna(subset=['date'])

# Ensure numeric columns exist
for col in ['cashAmount','upiAmount','totalOrders','totalAmount']:
    if col not in df.columns:
        df[col] = 0

# Convert numeric types
df['cashAmount'] = df['cashAmount'].astype(float)
df['upiAmount'] = df['upiAmount'].astype(float)
df['totalOrders'] = df['totalOrders'].astype(int)
df['totalAmount'] = df['totalAmount'].astype(float)

# Create full date range 01-03-2026 → 24-03-2026
all_dates = pd.date_range(start="2026-03-01", end="2026-03-24")
full_df = pd.DataFrame({'date': all_dates.strftime('%d-%m-%Y')})

# Merge to include missing days
final = full_df.merge(
    df[['date','cashAmount','upiAmount','totalOrders','totalAmount']],
    on='date', how='left'
).fillna(0)

# Convert numeric columns to int for clean Excel
final['cashAmount'] = final['cashAmount'].astype(int)
final['upiAmount'] = final['upiAmount'].astype(int)
final['totalOrders'] = final['totalOrders'].astype(int)
final['totalAmount'] = final['totalAmount'].astype(int)

# Rename columns to match your model
final = final.rename(columns={
    'cashAmount': 'Cash',
    'upiAmount': 'UPI',
    'totalOrders': 'Orders',
    'totalAmount': 'Total'
})

# Add totals row
totals = pd.DataFrame({
    'Date': ['Total'],
    'Cash': [final['Cash'].sum()],
    'UPI': [final['UPI'].sum()],
    'Orders': [final['Orders'].sum()],
    'Total': [final['Total'].sum()]
})

final = pd.concat([final, totals], ignore_index=True)

# Save final Excel
final.to_excel("March_Clean_Report_Model.xlsx", index=False)

print("✅ Excel created in the exact model you want!")