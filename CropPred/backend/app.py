from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
from api_utils import get_location, get_weather, get_soil_properties

app = Flask(__name__)
CORS(app)

# Load models
model = joblib.load("models/rf_model.joblib")
scaler = joblib.load("models/scaler.joblib")
label_encoder = joblib.load("models/label_encoder.joblib")

# Fallback values
AVG_SOIL = {"N": 50, "P": 40, "K": 50, "ph": 6.5}
AVG_WEATHER = {"temperature": 30, "humidity": 70, "rainfall": 5}
AVG_LOCATION = (28.6139, 77.2090, "Delhi")  # default coordinates


def predict_crops(N, P, K, ph, temp, humidity, rainfall):
    features = np.array([[N, P, K, temp, humidity, ph, rainfall]])
    scaled = scaler.transform(features)
    probs = model.predict_proba(scaled)[0]
    top_indices = probs.argsort()[-5:][::-1]
    crops = label_encoder.inverse_transform(top_indices)
    return crops.tolist()


@app.route("/predict/auto", methods=["GET"])
def predict_auto():
    try:
        # Safe location
        try:
            lat, lon, city = get_location()
        except:
            lat, lon, city = AVG_LOCATION

        # Safe weather
        try:
            weather = get_weather(lat, lon)
        except:
            weather = AVG_WEATHER

        # Safe soil
        try:
            soil = get_soil_properties(lat, lon)
            if not soil or None in soil.values():
                soil = AVG_SOIL
        except:
            soil = AVG_SOIL

        crops = predict_crops(
            soil["N"], soil["P"], soil["K"], soil["ph"],
            weather["temperature"], weather["humidity"], weather["rainfall"]
        )

        return jsonify({
            "city": city,
            "temperature": weather["temperature"],
            "humidity": weather["humidity"],
            "rainfall": weather["rainfall"],
            "N": soil["N"], "P": soil["P"], "K": soil["K"], "ph": soil["ph"],
            "crops": crops
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/predict/manual", methods=["POST"])
def predict_manual():
    try:
        data = request.json
        N, P, K, ph = data.get("N"), data.get("P"), data.get("K"), data.get("ph")

        # Safe location
        try:
            lat, lon, city = get_location()
        except:
            lat, lon, city = AVG_LOCATION

        # Safe weather
        try:
            weather = get_weather(lat, lon)
        except:
            weather = AVG_WEATHER

        crops = predict_crops(
            N, P, K, ph,
            weather["temperature"], weather["humidity"], weather["rainfall"]
        )

        return jsonify({
            "city": city,
            "temperature": weather["temperature"],
            "humidity": weather["humidity"],
            "rainfall": weather["rainfall"],
            "N": N, "P": P, "K": K, "ph": ph,
            "crops": crops
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
