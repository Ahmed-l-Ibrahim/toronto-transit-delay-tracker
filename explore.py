import pandas as pd

delays = pd.read_csv("data/delays.csv")
codes = pd.read_csv("data/codes.csv")

print("Rows:", len(delays))
print("Dates:", delays["Date"].min(), "to", delays["Date"].max())

print("\nMissing values:")
print(delays.isna().sum())

print("\nLines:")
print(delays["Line"].value_counts(dropna=False).head(20))

print("\nDifferent station names:", delays["Station"].nunique())
print(delays["Station"].value_counts().tail(10))

no_delay = (delays["Min Delay"] == 0).mean()
print(f"\nRecords with a 0 minute delay: {no_delay:.1%}")
print("Longest delays:", delays["Min Delay"].nlargest(5).tolist())

unknown = ~delays["Code"].isin(codes["CODE"])
print("\nRecords with an unknown code:", unknown.sum())

copies = delays.drop(columns="_id").duplicated().sum()
print("Exact copies:", copies)