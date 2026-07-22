import pandas as pd

pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

layoffs = pd.read_csv("data/layoffs_clean.csv")
jobs = pd.read_csv("data/current_jobs.csv")

companies = ["Robinhood", "Gemini", "Discord", "Airtable", "Affirm", "Instacart"]

results = []

for company in companies:
    # Match layoffs (case-insensitive, since CSV and our list might differ slightly)
    company_layoffs = layoffs[layoffs['company'].str.lower() == company.lower()]
    
    total_laid_off = company_layoffs['total_laid_off'].sum()
    most_recent_layoff = company_layoffs['date'].max()
    num_layoff_events = len(company_layoffs)
    
    # Match current jobs (note: our jobs CSV used lowercase company names)
    company_jobs = jobs[jobs['company'].str.lower() == company.lower()]
    open_jobs = len(company_jobs)
    
    results.append({
        "company": company,
        "total_laid_off": total_laid_off,
        "layoff_events": num_layoff_events,
        "most_recent_layoff": most_recent_layoff,
        "current_open_jobs": open_jobs
    })

comparison_df = pd.DataFrame(results)
print(comparison_df)

comparison_df.to_csv("data/comparison.csv", index=False)
print("\nSaved comparison to data/comparison.csv")

import datetime

def get_base_concern(most_recent_layoff_date):
    if pd.isnull(most_recent_layoff_date):
        return "Unknown"
    
    days_ago = (pd.Timestamp.now() - pd.to_datetime(most_recent_layoff_date)).days
    
    if days_ago <= 90:
        return "High"
    elif days_ago <= 365:
        return "Moderate"
    else:
        return "Lower"

def apply_hiring_modifier(base_concern, open_jobs):
    if open_jobs >= 100:
        if base_concern == "High":
            return "Moderate"
        elif base_concern == "Moderate":
            return "Lower"
    return base_concern

comparison_df['base_concern'] = comparison_df['most_recent_layoff'].apply(get_base_concern)
comparison_df['final_concern'] = comparison_df.apply(
    lambda row: apply_hiring_modifier(row['base_concern'], row['current_open_jobs']),
    axis=1
)

print("\n--- REPORT CARD ---")
print(comparison_df[['company', 'most_recent_layoff', 'current_open_jobs', 'base_concern', 'final_concern']])