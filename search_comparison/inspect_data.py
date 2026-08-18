import pandas as pd

file_path = "data/products.csv"

df = pd.read_csv(file_path)

print("Number of products:", len(df))

print("\nMissing values:")
print(df.isnull().sum())

print("\nData types:")
print(df.dtypes)