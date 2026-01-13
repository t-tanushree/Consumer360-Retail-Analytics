import sqlite3
import pandas as pd
from datetime import datetime

print("=== SCRIPT STARTED ===")

# Connect to database
conn = sqlite3.connect("retail.db")

# Load orders table
orders = pd.read_sql("SELECT * FROM orders", conn)

# Convert order_date to datetime
orders["order_date"] = pd.to_datetime(orders["order_date"])

# Analysis date
today = datetime(2023, 8, 1)

# -------- RFM CALCULATIONS --------
recency = (today - orders.groupby("customer_id")["order_date"].max()).dt.days
frequency = orders.groupby("customer_id")["order_id"].count()
monetary = orders.groupby("customer_id")["total_amount"].sum()

# Create RFM table
rfm = pd.DataFrame({
    "Recency": recency,
    "Frequency": frequency,
    "Monetary": monetary
})

# -------- SIMPLE SEGMENT LOGIC --------
def segment_customer(row):
    if row["Monetary"] >= 20000 and row["Frequency"] >= 2:
        return "High"
    elif row["Monetary"] >= 8000:
        return "Medium"
    else:
        return "Low"

rfm["Segment"] = rfm.apply(segment_customer, axis=1)

print("\nFINAL RFM + SEGMENT TABLE:")
print(rfm)

# -------- SAVE TO CSV --------
rfm.reset_index().to_csv("rfm_segments.csv", index=False)

print("\n✅ rfm_segments.csv created successfully")
print("=== SCRIPT ENDED ===")
