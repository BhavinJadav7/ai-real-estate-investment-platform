import pandas as pd

price_df = pd.read_csv("data/Value.csv")
rent_df = pd.read_csv("data/Rental.csv")

print("Price data shape:", price_df.shape)
print("Rent data shape:", rent_df.shape)

print(price_df.head())
# Get latest columns (last date)
latest_price_col = price_df.columns[-1]
latest_rent_col = rent_df.columns[-1]

price_latest = price_df[['RegionName', latest_price_col]].rename(
    columns={latest_price_col: 'price'}
)

rent_latest = rent_df[['RegionName', latest_rent_col]].rename(
    columns={latest_rent_col: 'rent'}
)
# ===== STEP 3: FEATURE ENGINEERING =====

# Get latest columns (last date)
latest_price_col = price_df.columns[-1]
latest_rent_col = rent_df.columns[-1]

price_latest = price_df[['RegionName', latest_price_col]].rename(
    columns={latest_price_col: 'price'}
)

rent_latest = rent_df[['RegionName', latest_rent_col]].rename(
    columns={latest_rent_col: 'rent'}
)

# Merge
merged = price_latest.merge(rent_latest, on='RegionName', how='inner')

# Rental yield
merged['yield'] = (merged['rent'] * 12) / merged['price']

# 5-year price growth
past_price_col = price_df.columns[-61]

price_past = price_df[['RegionName', past_price_col]].rename(
    columns={past_price_col: 'price_past'}
)

merged = merged.merge(price_past, on='RegionName')

merged['price_growth'] = (merged['price'] - merged['price_past']) / merged['price_past']

print("\n=== FINAL DATA ===")
print(merged[['RegionName', 'price', 'rent', 'yield', 'price_growth']].head())
# ===== STEP 4: RATING SYSTEM =====

def get_rating(row):
    y = row['yield']
    g = row['price_growth']

    if y > 0.07 and g > 0.25:
        return "A"
    elif y > 0.06 and g > 0.20:
        return "B"
    elif y > 0.05:
        return "C"
    else:
        return "D"

merged['rating'] = merged.apply(get_rating, axis=1)

print("\n=== WITH RATINGS ===")
print(merged[['RegionName', 'yield', 'price_growth', 'rating']].head())
# ===== STEP 6: SIMPLE AGENT INTERACTION =====

def explain(row):
    signal = ""

    if row['yield'] > 0.07:
        signal += "Strong rental income. "
    elif row['yield'] > 0.05:
        signal += "Moderate rental income. "
    else:
        signal += "Weak rental income. "

    if row['price_growth'] > 0.25:
        signal += "High market appreciation. "
    elif row['price_growth'] > 0.15:
        signal += "Stable growth. "
    else:
        signal += "Low growth outlook. "

    return f"""
=== AI INVESTMENT REPORT ===

Location: {row['RegionName']}

Key Metrics:
- Rental Yield: {row['yield']:.2%}
- Price Growth (5Y): {row['price_growth']:.2%}

Rating: {row['rating']}

Analysis:
{signal}

Recommendation:
{'Strong Buy' if row['rating']=='A' else
 'Buy' if row['rating']=='B' else
 'Hold / Cautious' if row['rating']=='C' else
 'Avoid'}
"""
print("\nAvailable cities:", merged['RegionName'].head(10).tolist())

# Create score
merged['score'] = (merged['yield'] * 0.6) + (merged['price_growth'] * 0.4)

# Create risk
merged['risk'] = merged['price_growth'].apply(
    lambda x: "High" if x > 0.5 else "Moderate" if x > 0.2 else "Low"
)

print("\n=== TOP INVESTMENT MARKETS (BALANCED) ===")

# IMPORTANT: include 'risk' inside selection
top = merged.sort_values(by='score', ascending=False)[
    ['RegionName','yield','price_growth','risk','rating']
].head(5)

print(top)
