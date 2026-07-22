import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/layoffs_clean.csv")

# Chart 1: Top 10 companies by total layoffs
top_companies = df.groupby('company')['total_laid_off'].sum().sort_values(ascending=False).head(10)

plt.figure(figsize=(10, 6))
top_companies.plot(kind='barh')
plt.title("Top 10 Companies by Total Layoffs")
plt.xlabel("Total Laid Off")
plt.gca().invert_yaxis()  # biggest company at the top
plt.tight_layout()
plt.savefig("data/chart_top_companies.png")
print("Saved chart_top_companies.png")
plt.close()

# Chart 2: Layoffs over time (by month)
monthly_layoffs = df.groupby('month')['total_laid_off'].sum()

plt.figure(figsize=(12, 6))
monthly_layoffs.plot(kind='line', marker='o')
plt.title("Total Layoffs by Month")
plt.xlabel("Month")
plt.ylabel("Total Laid Off")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("data/chart_monthly_trend.png")
print("Saved chart_monthly_trend.png")
plt.close()

# Chart 3: Top industries by total layoffs
industry_layoffs = df.groupby('industry')['total_laid_off'].sum().sort_values(ascending=False).head(10)

plt.figure(figsize=(10, 6))
industry_layoffs.plot(kind='barh', color='orange')
plt.title("Top 10 Industries by Total Layoffs")
plt.xlabel("Total Laid Off")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig("data/chart_industry.png")
print("Saved chart_industry.png")
plt.close()