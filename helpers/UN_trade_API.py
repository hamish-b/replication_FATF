import requests
import pandas as pd
from pathlib import Path
import time
import os
from dotenv import load_dotenv

load_dotenv()

API_key = os.getenv("API_key")

def get_comtrade(reporter="842,156,699", partner="842,156,699", periods=range(2014, 2021),
                 API_key=API_key, save_path="data/raw/comtrade.parquet"):

    base_url = "https://comtradeapi.un.org/data/v1/get/C/A/HS"

    headers = {"Ocp-Apim-Subscription-Key": API_key}

    periods = [periods] if isinstance(periods, int) else list(periods)

    dfs = []

    for year in periods:

        year_dfs = []

        for flow in ["X", "M"]:

            params = {
                "period": year,
                "flowCode": flow,
                "cmdCode": "AG6",
                "customsCode": "C00",
                "motCode": 0,
                "partner2Code": 0,
                "maxRecords": 100000
            }

            if str(partner).lower() != "all":
                params["partnerCode"] = partner

            if str(reporter).lower() != "all":
                params["reporterCode"] = reporter

            response = requests.get(
                base_url,
                params=params,
                headers=headers,
                timeout=120
            )

            response.raise_for_status()

            result = response.json()
            year_dfs.append(pd.DataFrame(result["data"]))
            time.sleep(1) # to ensure we don't call the API too often within seconds
            print(f"Retrieved {flow} for {year}: {result.get('count', 0)} records")

        # Combine exports and imports for this year
        dfs.append(pd.concat(year_dfs, ignore_index=True))

    df = pd.concat(dfs, ignore_index=True)

    save_path = Path(save_path)
    save_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(save_path, index=False)

    print(f"Saved {len(df):,} observations to {save_path}")

    return df
