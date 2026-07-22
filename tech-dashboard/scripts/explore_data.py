import pandas as pd

pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

df = pd.read_csv("data/layoffs.csv")

print("Shape (rows, columns):", df.shape)
print("\n--- COLUMN INFO ---")
print(df.info())

print("\n--- MISSING VALUES PER COLUMN ---")
print(df.isnull().sum())

print("\n--- FIRST 5 ROWS ---")
print(df.head())