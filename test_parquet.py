import pandas as pd

df = pd.read_parquet("data/incoming/cdr_2026-04-01.parquet")

print(df.head())
print(df.columns)