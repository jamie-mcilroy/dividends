import pandas as pd
import numpy as np

INPUT_FILE = "dividends_pivot.csv"
OUTPUT_FILE = "dividends_pivot_with_growth.csv"

# Load pivot table
df = pd.read_csv(INPUT_FILE)

# Clean column names (remove .0 or spaces)
df.columns = [str(c).strip().split(".")[0] for c in df.columns]

# Convert year columns to numeric
for col in df.columns[1:]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 🔤 Clean symbol names — remove trailing ".TO" or ".to"
if "Symbol" in df.columns:
    df["Symbol"] = df["Symbol"].str.replace(r"\.to$", "", case=False, regex=True)

# Helper to compute % growth between two years
def pct_growth(start, end):
    start_col, end_col = str(start), str(end)
    if start_col in df.columns and end_col in df.columns:
        return ((df[end_col] - df[start_col]) / df[start_col]) * 100
    else:
        print(f"⚠️ Missing one of the columns: {start_col}, {end_col}")
        return pd.Series([np.nan] * len(df), index=df.index)

# Helper to compute CAGR
def cagr(start, end, years):
    start_col, end_col = str(start), str(end)
    if start_col in df.columns and end_col in df.columns:
        ratio = df[end_col] / df[start_col]
        return ((ratio ** (1 / years)) - 1) * 100
    else:
        print(f"⚠️ Missing one of the columns for CAGR: {start_col}, {end_col}")
        return pd.Series([np.nan] * len(df), index=df.index)

# Compute metrics (ignore 2025 or beyond)
df["3yr growth"] = pct_growth(2022, 2024).round(2)
df["5yr growth"] = pct_growth(2020, 2024).round(2)
df["3yr CAGR"] = cagr(2022, 2024, 2).round(2)  # 2022→2024 spans 2 full years
df["5yr CAGR"] = cagr(2020, 2024, 4).round(2)  # 2020→2024 spans 4 full years

# Replace infinities or invalids
df.replace([float("inf"), -float("inf")], np.nan, inplace=True)

# Save results
df.to_csv(OUTPUT_FILE, index=False)
print(f"✅ Saved growth metrics (3yr & 5yr CAGR) to {OUTPUT_FILE}")

# Preview
print("\n📊 Preview:")
print(df[["Symbol", "3yr growth", "5yr growth", "3yr CAGR", "5yr CAGR"]].head())