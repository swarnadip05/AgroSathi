import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set DATA_GOV_API_KEY in your environment (from data.gov.in)
API_KEY = os.environ.get("DATA_GOV_API_KEY", "")
RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"  # daily mandi prices

BASE_URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"

@app.get("/prices")
def get_prices(limit: int = 1000):
    if not API_KEY:
        raise HTTPException(status_code=500, detail="DATA_GOV_API_KEY environment variable is not set")
    params = {
        "api-key": API_KEY,
        "format": "json",
        "limit": limit
    }

    try:
        resp = requests.get(BASE_URL, params=params, timeout=15)
        resp.raise_for_status()
        raw = resp.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching data: {e}")

    records = raw.get("records", [])
    if not records:
        raise HTTPException(status_code=404, detail="No data found")

    processed = []
    for rec in records:
        processed.append({
            "commodity": rec.get("commodity"),
            "market": rec.get("market"),
            "state": rec.get("state"),
            "min_price": rec.get("min_price"),
            "max_price": rec.get("max_price"),
            "modal_price": rec.get("modal_price"),
            "date": rec.get("arrival_date")
        })

    return {"data": processed}
