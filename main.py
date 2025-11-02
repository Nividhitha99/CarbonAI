from carbon_backend import get_carbon_snapshot
import json, os
from datetime import datetime

def display_snapshot():
    data = get_carbon_snapshot()

    print(f"\n🕒 Snapshot Time: {data['timestamp']}")
    print("\n💨 Carbon Emission Summary (Last 24 Hours)")
    print("-----------------------------------------")

    print("🌐 Websites:")
    for k, v in data["site_summary"].items():
        print(f" - {k:<20} {v:.2f} g CO₂")

    print("\n🖥️ Applications:")
    for k, v in data["app_summary"].items():
        print(f" - {k:<20} {v:.2f} g CO₂")

    print(f"\nTotal CO₂ emitted (now): {data['total_co2']:.3f} g/min")
    log_emission(data['total_co2'])
    print("\n🧠 Gemini Tip:\n", data["ai_tip"], "\n")

    

def log_emission(total_co2):
    """Automatically logs emission to emission_log.json every run."""
    log_path = "emission_log.json"
    entry = {"timestamp": datetime.now().isoformat(), "total_co2": round(total_co2, 3)}

    # Load or initialize
    if os.path.exists(log_path):
        try:
            with open(log_path, "r") as f:
                data = json.load(f)
        except:
            data = []
    else:
        data = []

    data.append(entry)
    # Keep only latest 500 entries
    data = data[-500:]

    with open(log_path, "w") as f:
        json.dump(data, f, indent=2)






if __name__ == "__main__":
    print("🌿 Starting Carbon AI Monitor ...")
    display_snapshot()
