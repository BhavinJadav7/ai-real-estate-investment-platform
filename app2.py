import streamlit as st
import pandas as pd

# =========================================
# LOAD DATA
# =========================================

price_df = pd.read_csv("data/Value.csv")
rent_df = pd.read_csv("data/Rental.csv")

# =========================================
# FEATURE ENGINEERING
# =========================================

# Latest columns
latest_price_col = price_df.columns[-1]
latest_rent_col = rent_df.columns[-1]

# Latest price data
price_latest = price_df[['RegionName', latest_price_col]].rename(
columns={latest_price_col: 'price'}
)

# Latest rent data
rent_latest = rent_df[['RegionName', latest_rent_col]].rename(
columns={late   st_rent_col: 'rent'}
)

# Merge datasets
merged = price_latest.merge(rent_latest, on='RegionName', how='inner')

# Rental Yield
merged['yield'] = (merged['rent'] * 12) / merged['price']

# 5-Year Growth
past_price_col = price_df.columns[-61]

price_past = price_df[['RegionName', past_price_col]].rename(
columns={past_price_col: 'price_past'}
)

merged = merged.merge(price_past, on='RegionName')

merged['price_growth'] = (
(merged['price'] - merged['price_past'])
/ merged['price_past']
)

# =========================================
# SCORE + RISK
# =========================================

merged['score'] = (
(merged['yield'] * 0.6)
+ (merged['price_growth'] * 0.4)
)

merged['risk'] = merged['price_growth'].apply(
lambda x: "High"
if x > 0.5
else "Moderate"
if x > 0.2
else "Low"
)

# =========================================
# RATING SYSTEM
# =========================================

def get_rating(row):

if row['yield'] > 0.07 and row['price_growth'] > 0.25:
    return "A"

elif row['yield'] > 0.06:
    return "B"

elif row['yield'] > 0.05:
    return "C"

else:
    return "D"


merged['rating'] = merged.apply(get_rating, axis=1)

# =========================================
# STREAMLIT UI
# =========================================

st.set_page_config(
page_title="AI Real Estate Investment Analyzer",
page_icon="🏠",
layout="centered"
)

st.title("🏠 AI Real Estate Investment Analyzer")

st.caption(
"AI-powered real estate investment intelligence platform"
)

# City Selection
city = st.selectbox(
"Select a City",
merged['RegionName']
)

# =========================================
# ANALYZE BUTTON
# =========================================

if st.button("Analyze"):

row = merged[
    merged['RegionName'] == city
].iloc[0]

st.subheader("📊 Investment Metrics")

st.write(f"Rental Yield: {row['yield']:.2%}")
st.write(f"Price Growth (5Y): {row['price_growth']:.2%}")
st.write(f"Risk Level: {row['risk']}")
st.write(f"Rating: {row['rating']}")

col1.metric(
    "Rental Yield",
    f"{row['yield']:.2%}"
)

col2.metric(
    "Price Growth (5Y)",
    f"{row['price_growth']:.2%}"
)

col1.metric(
    "Risk Level",
    row['risk']
)

col2.metric(
    "Rating",
    row['rating']
)

st.subheader("🧠 AI Insight")

if row['rating'] == "A":

    st.success(
        "Strong investment opportunity with high return and growth."
    )

elif row['rating'] == "B":

    st.info(
        "Balanced investment with moderate return and growth."
    )

elif row['rating'] == "C":

    st.warning(
        "Moderate returns with some risk."
    )

else:

    st.error(
        "Low return potential. Not an attractive investment."
    )

# =========================================
# TOP MARKETS
# =========================================

st.subheader("🔥 Top Investment Markets")

top_markets = merged.sort_values(
by='score',
ascending=False
)[
['RegionName', 'yield', 'price_growth', 'risk', 'rating']
].head(5)

st.dataframe(top_markets)