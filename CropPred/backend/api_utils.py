import os
import requests

OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY", "")

def safe_request(url, params=None):
    r = requests.get(url, params=params, timeout=15)
    if r.status_code != 200:
        raise Exception(f"API Error {r.status_code}: {r.text}")
    return r.json()

def get_location():
    url = "http://ip-api.com/json/"
    data = safe_request(url)
    return data.get("lat"), data.get("lon"), data.get("city", "Unknown")

def get_weather(lat, lon):
    if not OPENWEATHER_API_KEY:
        raise ValueError("OPENWEATHER_API_KEY environment variable is not set")
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = dict(lat=lat, lon=lon, units="metric", appid=OPENWEATHER_API_KEY)
    data = safe_request(url, params=params)

    temp = data["main"]["temp"]
    humidity = data["main"]["humidity"]
    rainfall = 0.0
    if "rain" in data and isinstance(data["rain"], dict):
        rainfall = data["rain"].get("1h", data["rain"].get("3h", 0.0))
    return dict(temperature=temp, humidity=humidity, rainfall=rainfall)

# --- SoilGrids via WCS ---
def query_soilgrids(lat, lon, coverage_id):
    """
    Query a single SoilGrids WCS layer for given lat/lon.
    coverage_id examples:
      phh2o_sl1_250m (pH H2O, 0-5cm)
      nitrogen_sl1_250m (total nitrogen, 0-5cm)
      phosphorus_sl1_250m
      potassium_sl1_250m
    """
    base_url = f"https://maps.isric.org/mapserv?map=/{coverage_id.split('_')[0]}.map"
    params = {
        "SERVICE": "WCS",
        "VERSION": "2.0.1",
        "REQUEST": "GetCoverage",
        "COVERAGEID": coverage_id,
        "SUBSET": [f"lat({lat},{lat})", f"lon({lon},{lon})"],
        "FORMAT": "application/json"
    }
    r = requests.get(base_url, params=params, timeout=20)
    if r.status_code == 200:
        try:
            return r.json()
        except Exception:
            return None
    return None

def get_soil_properties(lat, lon):
    """
    Try SoilGrids for N, P, K, pH. Return dict with values or None if missing.
    """
    try:
        ph_data = query_soilgrids(lat, lon, "phh2o_sl1_250m")
        n_data  = query_soilgrids(lat, lon, "nitrogen_sl1_250m")
        p_data  = query_soilgrids(lat, lon, "phosphorus_sl1_250m")
        k_data  = query_soilgrids(lat, lon, "potassium_sl1_250m")

        # Parse JSON depending on SoilGrids output structure
        ph = ph_data.get("coverage", {}).get("values", [[None]])[0][0] if ph_data else None
        N  = n_data.get("coverage", {}).get("values", [[None]])[0][0] if n_data else None
        P  = p_data.get("coverage", {}).get("values", [[None]])[0][0] if p_data else None
        K  = k_data.get("coverage", {}).get("values", [[None]])[0][0] if k_data else None

        return dict(N=N, P=P, K=K, ph=ph)
    except Exception:
        return dict(N=None, P=None, K=None, ph=None)
