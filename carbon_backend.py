import os
import psutil
import sqlite3
import shutil
import json
import requests
from datetime import datetime, timedelta
from urllib.parse import urlparse

# ---------------- CONFIG ----------------
API_KEY = "AIzaSyD0emVSiwk4XsNBcW6gKBenmRcg4I6TMqQ"
MODEL = "gemini-2.5-flash"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"

LOG_FILE = "eco_log.json"
HISTORY_LIMIT = 20
CPU_TO_CO2 = 0.0025  # g CO₂ per %CPU per minute


# ---------------- HELPERS ----------------
def simplify_domain(url):
    """Extract readable site name like 'YouTube' or fallback to domain root (e.g., expedia.com -> Expedia)."""
    try:
        domain = urlparse(url).netloc.lower()
        if not domain:
            return "Unknown"

        # Known mappings
        if "youtube" in domain: return "YouTube"
        if "linkedin" in domain: return "LinkedIn"
        if "gmail" in domain: return "Gmail"
        if "chatgpt" in domain: return "ChatGPT"
        if "aistudio" in domain: return "Google AI Studio"
        if "cloud.google" in domain: return "Google Cloud"
        if "mail.google" in domain: return "Mail"

        # Otherwise extract domain root (e.g., www.expedia.com → Expedia)
        parts = domain.split(".")
        if len(parts) >= 2:
            # remove www or country code prefixes/suffixes
            core = parts[-2] if parts[-1] in ["com", "org", "net", "in", "us", "co", "ai", "io"] else parts[0]
            if core in ["www", "m", "app"]:  # skip common subdomains
                core = parts[-3] if len(parts) >= 3 else parts[-2]
            return core.capitalize()

        return domain.capitalize()

    except Exception:
        return "Unknown"



def map_process_name(proc):
    """Convert .exe names into human-friendly app labels."""
    mapping = {
        "svchost.exe": "Windows Service Host",
        "csrss.exe": "Client/Server Runtime",
        "wininit.exe": "Windows Initialization",
        "services.exe": "System Service Controller",
        "onedrive.exe": "Microsoft OneDrive",
        "chrome.exe": "Google Chrome",
        "discord.exe": "Discord",
        "spotify.exe": "Spotify",
        "notepad++.exe": "Notepad++",
        "explorer.exe": "File Explorer",
        "sqlservr.exe": "Microsoft SQL Server",
        "cmd.exe": "Command Prompt",
        "python.exe": "Python Interpreter",
        "powershell.exe": "Windows PowerShell",
        "vmware-tray.exe": "VMware Tray",
        "msedge.exe": "Microsoft Edge",
        "teams.exe": "Microsoft Teams",
        "whatsapp.exe": "WhatsApp Desktop",
        "notion.exe": "Notion",
        "cursor.exe": "Cursor Editor",
        "dcnginx.exe": "Dell/Network Gateway",
        "spotify.exe": "Spotify",
        "lively.exe": "Lively Wallpapers",
    }
    return mapping.get(proc.lower(), proc)


# ---------------- DATA SOURCES ----------------
def get_recent_chrome_urls(limit=HISTORY_LIMIT):
    history_path = os.path.expanduser(
        r"~\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\History"
    )
    if not os.path.exists(history_path):
        return []

    urls = []
    temp_copy = "chrome_history_temp.db"
    try:
        shutil.copy2(history_path, temp_copy)
        conn = sqlite3.connect(temp_copy)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT url, title, last_visit_time FROM urls "
            "ORDER BY last_visit_time DESC LIMIT ?",
            (limit,)
        )
        urls = cursor.fetchall()
        conn.close()
    except Exception:
        pass
    finally:
        if os.path.exists(temp_copy):
            os.remove(temp_copy)

    result = []
    for u in urls:
        name = simplify_domain(u[0])
        # small baseline usage per active tab
        result.append({"name": name, "url": u[0], "cpu": 1.5})
    return result


def get_running_apps():
    """Get list of active apps with nonzero or meaningful CPU usage."""
    apps = []
    for proc in psutil.process_iter(["name"]):
        try:
            # Force a small delay to get accurate CPU%
            cpu = proc.cpu_percent(interval=0.1)
            name = map_process_name(proc.info["name"])
            if cpu > 0.05:  # skip almost-idle ones
                apps.append({"name": name, "cpu": round(cpu, 2)})
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    # sort by CPU usage descending and take top 10
    apps.sort(key=lambda x: x["cpu"], reverse=True)
    return apps[:10]


def estimate_co2(cpu_usage_sum):
    return round(cpu_usage_sum * CPU_TO_CO2, 3)


# ---------------- LOGGING ----------------
def append_log_entry(sites, apps, total_co2):
    entry = {
        "timestamp": datetime.now().isoformat(),
        "sites": sites,
        "apps": apps,
        "total_co2": total_co2
    }

    logs = []
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r") as f:
                logs = json.load(f)
        except Exception:
            pass

    logs.append(entry)

    cutoff = datetime.now() - timedelta(hours=24)
    logs = [l for l in logs if datetime.fromisoformat(l["timestamp"]) > cutoff]

    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)


def summarize_last_24h():
    if not os.path.exists(LOG_FILE):
        return {}, {}

    with open(LOG_FILE, "r") as f:
        logs = json.load(f)

    site_co2 = {}
    app_co2 = {}
    for log in logs:
        for s in log["sites"]:
            site_co2[s["name"]] = site_co2.get(s["name"], 0) + s.get("cpu", 1) * CPU_TO_CO2
        for a in log["apps"]:
            app_co2[a["name"]] = app_co2.get(a["name"], 0) + a.get("cpu", 0) * CPU_TO_CO2

    # Remove zeros
    site_co2 = {k: round(v, 2) for k, v in site_co2.items() if v > 0.001}
    app_co2 = {k: round(v, 2) for k, v in app_co2.items() if v > 0.001}
    return site_co2, app_co2


# ---------------- AI INSIGHT ----------------
def get_ai_insight(site_summary, app_summary):
    sites_str = "\n".join([f"- {k}: {v:.2f} g CO₂" for k, v in site_summary.items()])
    apps_str = "\n".join([f"- {k}: {v:.2f} g CO₂" for k, v in app_summary.items()])

    prompt = f"""
    You are an eco-efficiency advisor.
    Here is the user's 24-hour digital carbon emission summary:

    Websites:
    {sites_str}

    Applications:
    {apps_str}

    Identify heavy consumers (like YouTube or streaming apps),
    mention any app that has been open for hours,
    and provide one personalized recommendation with a motivational tone.
    """

    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    try:
        r = requests.post(GEMINI_URL, json=payload, timeout=30)
        if r.status_code == 200:
            data = r.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
        else:
            return f"(AI Tip unavailable – code {r.status_code})"
    except Exception as e:
        return f"(Error contacting Gemini – {e})"


# ---------------- MAIN SNAPSHOT ----------------
def get_carbon_snapshot():
    sites = get_recent_chrome_urls()
    apps = get_running_apps()
    total_cpu = sum(a["cpu"] for a in apps)
    if not apps:
       print("⚠️ No active desktop apps detected (all idle).")

    total_co2 = estimate_co2(total_cpu)

    append_log_entry(sites, apps, total_co2)
    site_summary, app_summary = summarize_last_24h()
    ai_tip = get_ai_insight(site_summary, app_summary)

    return {
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "site_summary": site_summary,
        "app_summary": app_summary,
        "total_co2": total_co2,
        "ai_tip": ai_tip
    }
