import pandas as pd

pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

# Load the cleaned data, not the raw one
df = pd.read_csv("data/layoffs_clean.csv")

# Question 1: Top 10 companies by total layoffs
top_companies = df.groupby('company')['total_laid_off'].sum().sort_values(ascending=False).head(10)

print("--- TOP 10 COMPANIES BY TOTAL LAYOFFS ---")
print(top_companies)

# Question 2: Layoffs by month
monthly_layoffs = df.groupby('month')['total_laid_off'].sum()

print("\n--- LAYOFFS BY MONTH ---")
print(monthly_layoffs.tail(15))  # last 15 months, most recent trend

# Question 3: Layoffs by industry
industry_layoffs = df.groupby('industry')['total_laid_off'].sum().sort_values(ascending=False)

print("\n--- LAYOFFS BY INDUSTRY ---")
print(industry_layoffs.head(10))