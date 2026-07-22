import pandas as pd

pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

# Load raw data
df = pd.read_csv("data/layoffs.csv")

# 1. Convert 'date' from text to a real date type
df['date'] = pd.to_datetime(df['date'], errors='coerce', format='mixed')

# 2. Flag which rows are missing total_laid_off or percentage_laid_off
df['has_total_laid_off'] = df['total_laid_off'].notnull()
df['has_percentage_laid_off'] = df['percentage_laid_off'].notnull()

# 3. Pull out year and month for easier grouping later
df['year'] = df['date'].dt.year
df['month'] = df['date'].dt.to_period('M')

# Quick sanity checks
print("Date range:", df['date'].min(), "to", df['date'].max())
print("\nRows with NO usable layoff number at all (both missing):")
print(((~df['has_total_laid_off']) & (~df['has_percentage_laid_off'])).sum())

print("\nSample of cleaned data:")
print(df[['company', 'date', 'year', 'month', 'total_laid_off', 'percentage_laid_off']].head(10))
# Check how many dates failed to parse
print("\nRows where date failed to parse:", df['date'].isnull().sum())
# Save the cleaned version so we don't redo this every time
df.to_csv("data/layoffs_clean.csv", index=False)
print("\nSaved cleaned data to data/layoffs_clean.csv")