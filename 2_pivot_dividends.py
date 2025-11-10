import pandas as pd

INPUT_FILE = "dividends_all.csv"
OUTPUT_FILE = "dividends_pivot.csv"

# Load file
df = pd.read_csv(INPUT_FILE)

# Ensure 'Date' exists and force datetime conversion
if "Date" not in df.columns:
    raise SystemExit("❌ 'Date' column not found in the input file.")

# Convert to datetime, whether it's a string or numeric timestamp
try:
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", infer_datetime_format=True)
except Exception as e:
    raise SystemExit(f"❌ Failed to parse dates: {e}")

# Drop rows with invalid dates
df = df.dropna(subset=["Date"])

# ✅ Confirm dtype
print("Date dtype after conversion:", df["Date"].dtype)

# Extract year safely
df["Year"] = df["Date"].apply(lambda d: d.year)

# Group and pivot
annual = (
    df.groupby(["Symbol", "Year"], as_index=False)["Dividend"]
      .sum()
      .round(2)
)

pivot = (
    annual.pivot(index="Symbol", columns="Year", values="Dividend")
          .fillna(0)
          .sort_index(axis=1)
)

pivot = pivot.reset_index()

# Save results
pivot.to_csv(OUTPUT_FILE, index=False)
print(f"✅ Saved pivot table to {OUTPUT_FILE}")
print("\n📊 Preview:")
print(pivot.head())