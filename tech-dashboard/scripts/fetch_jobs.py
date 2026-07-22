import requests
import pandas as pd

# Companies confirmed to have both layoff data AND a working Greenhouse board
companies = ["robinhood", "gemini", "discord", "airtable", "affirm", "instacart"]

all_jobs = []

for company in companies:
    url = f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        job_count = len(data["jobs"])
        print(f"{company}: {job_count} open jobs")
        
        for job in data["jobs"]:
            all_jobs.append({
                "company": company,
                "job_title": job["title"],
                "location": job["location"]["name"],
                "updated_at": job["updated_at"]
            })
    else:
        print(f"{company}: failed to fetch (status {response.status_code})")

# Turn the list into a DataFrame and save it
jobs_df = pd.DataFrame(all_jobs)
jobs_df.to_csv("data/current_jobs.csv", index=False)
print(f"\nSaved {len(jobs_df)} total job postings to data/current_jobs.csv")