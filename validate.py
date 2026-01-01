import pandas as pd

df = pd.read_csv("synthetic_icu_data.csv")

print(df.describe())
print(df.isna().sum())
print(df["risk_label"].value_counts())
