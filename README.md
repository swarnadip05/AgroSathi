# AgroSathi

Smart agriculture suite consisting of three modules:

1. **CropPred** (`CropPred/`): Flask backend + static frontend recommending top crops from soil nutrients (`N`, `P`, `K`, `pH`) and live/fallback weather & SoilGrids data using a trained RandomForest classifier (`rf_model.joblib`).
2. **LiveMarket** (`LiveMarket/`): FastAPI backend + static frontend fetching daily mandi commodity prices from `api.data.gov.in`.
3. **PlantDisease** (`PlantDisease/`): PyTorch ResNet50 model + Streamlit app for plant leaf disease classification.

## Environment Variables

Copy `.env.example` to `.env` (or export variables in your shell) before running the services:

- `OPENWEATHER_API_KEY`: OpenWeatherMap API key for `CropPred/backend/api_utils.py` (falls back to default weather values if unset or unreachable).
- `DATA_GOV_API_KEY`: data.gov.in API key for `LiveMarket/backend/app.py`.

## Setup & Running

Install dependencies:
```powershell
pip install -r requirements.txt
```

- **CropPred:** Run `CropPred/run.bat` (or `cd CropPred/backend && python app.py` and serve `CropPred/frontend`).
- **LiveMarket:** Run `LiveMarket/run.bat` (or `cd LiveMarket/backend && uvicorn app:app --reload --port 8000` and open `LiveMarket/frontend/index.html`).
- **PlantDisease:** Train `PlantDisease/train.py` on `data/train` and `data/val` to produce `plant_disease_model.pth`, then run `streamlit run PlantDisease/app.py`.
