import pandas as pd
import streamlit as st

df = pd.read_excel("ernakulam_wheat_2024_2026.xlsx")
df = df[pd.to_numeric(df["Year"], errors="coerce").notna()].copy()
df["kg"] = df["AAY (kg)"] + df["PHH (kg)"]
df["date"] = pd.to_datetime(df["Month"] + " " + df["Year"].astype(int).astype(str), format="%B %Y")
data = df[df["kg"].notna() & (df["date"] != "2026-04-01")].sort_values("date")
kg = data.set_index("date")["kg"]

# Test three methods on the last 5 months
errors = {}
for name, n in {"Last month": 1, "3-month average": 3, "6-month average": 6}.items():
    miss = [abs(kg.iloc[i] - kg.iloc[i - n:i].mean()) for i in range(len(kg) - 5, len(kg))]
    errors[name] = (sum(miss) / 5, n)

best = min(errors, key=lambda name: errors[name][0])
error, n = errors[best]
forecast = kg.tail(n).mean()
next_month = kg.index[-1] + pd.DateOffset(months=1)

st.title("Smart ration system: wheat forecast")
st.caption("Ernakulam district, AAY + PHH cards. A proof of concept using ePoS data.")
st.metric(f"Forecast for {next_month:%B %Y}", f"{forecast:,.0f} kg")
st.write("Best method:", best)
st.line_chart(kg)
st.table(pd.DataFrame({"Method": list(errors), "Average error (kg)": [f"{e:,.0f}" for e, _ in errors.values()]}))

stock = st.number_input("Stock in store (kg, sample value)", min_value=0, value=100000)
st.subheader(f"Suggested order: {max(0, forecast + error - stock):,.0f} kg")
