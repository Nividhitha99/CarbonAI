from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import os
from carbon_backend import get_carbon_snapshot
import numpy as np
import datetime
from datetime import datetime, timedelta
import json
from sklearn.linear_model import LinearRegression

app = Flask(__name__)
CORS(app)

# Replace with your real Gemini key
GEMINI_API_KEY = "AIzaSyD0emVSiwk4XsNBcW6gKBenmRcg4I6TMqQ"

@app.route('/api/snapshot')
def api_snapshot():
    data = get_carbon_snapshot()
    return jsonify(data)

@app.route('/api/ai-insights', methods=['POST'])
def ai_insights():
    """
    Accepts frontend JSON (site + app summary) and returns Gemini analysis text
    """
    payload = request.get_json()
    sites = payload.get("sites", {})
    apps = payload.get("apps", {})
    hours = payload.get("hours", 24)

    # Compose a prompt for Gemini
    prompt = f"""
    You are an eco-efficiency advisor. 
    Analyze the following digital carbon usage for the last {hours} hours and return actionable insights.

    Website CO2 (g): {sites}
    Application CO2 (g): {apps}

    Please summarize:
    1. The biggest carbon contributors.
    2. Behavioral insights (idle vs active usage).
    3. Two actionable eco-tips (one for websites, one for applications).
    Format your output cleanly in markdown with emojis.
    """

    gemini_url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

    headers = {"Content-Type": "application/json"}
    body = {"contents": [{"parts": [{"text": prompt}]}]}

    try:
        res = requests.post(gemini_url, headers=headers, json=body, timeout=25)
        result = res.json()
        ai_text = result["candidates"][0]["content"]["parts"][0]["text"]
        return jsonify({"insight": ai_text})
    except Exception as e:
        print("AI error:", e)
        return jsonify({"insight": "⚠️ Unable to fetch AI insights right now."})



@app.route("/api/predict", methods=["GET"])
def predict_future():
    """Predicts CO₂ emissions for the next 7 days from the emission_log.json"""
    log_path = "emission_log.json"
    if not os.path.exists(log_path):
        return jsonify({"error": "No emission log available"}), 404

    with open(log_path, "r") as f:
        data = json.load(f)

    if len(data) < 3:
        return jsonify({"error": "Not enough data to predict"}), 400

    # Prepare numeric time index (minutes since first entry)
    times = np.array([
        (datetime.fromisoformat(d["timestamp"]) - datetime.fromisoformat(data[0]["timestamp"])).total_seconds() / 60
        for d in data
    ]).reshape(-1, 1)
    values = np.array([d["total_co2"] for d in data])

    # Linear regression prediction
    model = LinearRegression().fit(times, values)
    future_times = np.linspace(times[-1] + 60, times[-1] + 60 * 24 * 7, 24 * 7).reshape(-1, 1)
    future_preds = model.predict(future_times)

    future_data = [
        {"timestamp": (datetime.now() + timedelta(hours=i)).isoformat(), "predicted_co2": float(v)}
        for i, v in enumerate(future_preds)
    ]
    return jsonify(future_data)


 
if __name__ == '__main__':
    app.run(debug=True)
