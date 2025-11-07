import requests
import pandas as pd
import os
from datetime import date

def fetch_daily_nav():
    url = 'https://www.amfiindia.com/spages/NAVAll.txt'
    # url = 'https://portal.amfiindia.com/DownloadNAVHistoryReport_Po.aspx?mf=120443'
    response = requests.get(url)
    response.encoding = 'utf-8'
    lines = response.text.splitlines()
   
    data = []
    for line in lines:
        parts = line.split(';')
        if len(parts) >= 6 and parts[0].isdigit():
            data.append({
                "scheme_code": parts[0],
                "isin_payout": parts[1],
                "isin_reinvest": parts[2],
                "scheme_name": parts[3],
                "nav": float(parts[4]) if parts[4].replace('.', '', 1).isdigit() else None,
                "date": parts[5]
            })
			

    df = pd.DataFrame(data)
    os.makedirs("data/daily_nav", exist_ok=True)
    file_path = f"data/daily_nav/nav_{date.today()}.csv"
    df.to_csv(file_path, index=False)
    print(f"✅ Saved {len(df)} records to {file_path}")
    return df


fetch_daily_nav()