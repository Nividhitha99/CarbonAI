import React, { useEffect, useState } from "react";
import { fetchSnapshot } from "./api";
import EmissionChart from "./components/EmissionChart";
import EmissionBreakdown from "./components/EmissionBreakdown";
import EcoTip from "./components/EcoTip";
import PredictionChart from "./components/PredictionChart";
import Slider from "@mui/material/Slider";

// ----------- AI Insights Fetcher -------------
const getAIInsights = async (sites, apps, hours) => {
  try {
    const response = await fetch("http://127.0.0.1:5000/api/ai-insights", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sites, apps, hours }),
    });
    const data = await response.json();
    return data.insight;
  } catch (err) {
    console.error("AI Insights error:", err);
    return "⚠️ AI insights unavailable at the moment.";
  }
};

// ----------- MAIN APP COMPONENT -------------
const App = () => {
  const [snapshot, setSnapshot] = useState(null);
  const [hours, setHours] = useState(24);
  const [aiTip, setAiTip] = useState("Loading AI insights...");
  const [loading, setLoading] = useState(true);
  const [prediction, setPrediction] = useState([]);

  // ✅ Fetch snapshot once when the app starts
  useEffect(() => {
    let isMounted = true;
    const loadSnapshot = async () => {
      try {
        const data = await fetchSnapshot();
        if (isMounted) {
          setSnapshot(data);
          setLoading(false);
        }
      } catch (error) {
        console.error("Error loading snapshot:", error);
        setLoading(false);
      }
    };
    loadSnapshot();
    return () => {
      isMounted = false;
    };
  }, []);

  // ✅ Fetch predictions on mount
  useEffect(() => {
    fetch("http://127.0.0.1:5000/api/predict")
      .then((res) => res.json())
      .then((data) => {
        if (!data.error) setPrediction(data);
      })
      .catch((err) => console.error("Prediction fetch error:", err));
  }, []);

  // ✅ Debounced AI Insights (prevents API flooding)
  useEffect(() => {
    if (!snapshot) return;
    const timeoutId = setTimeout(async () => {
      const aiResponse = await getAIInsights(snapshot.site_summary, snapshot.app_summary, hours);
      setAiTip(aiResponse);
    }, 700);
    return () => clearTimeout(timeoutId);
  }, [hours, snapshot]);

  // ✅ Show loading state
  if (loading || !snapshot)
    return (
      <div
        style={{
          textAlign: "center",
          marginTop: "120px",
          color: "#9CA3AF",
          fontFamily: "Poppins, sans-serif",
        }}
      >
        <h2 style={{ fontWeight: 400 }}>Loading your Carbon AI Dashboard...</h2>
      </div>
    );

  // ✅ Transform backend JSON into frontend arrays
  const websites = Object.entries(snapshot.site_summary || {}).map(([name, co2]) => ({ name, co2 }));
  const apps = Object.entries(snapshot.app_summary || {}).map(([name, co2]) => ({ name, co2 }));

  // ✅ Scale emissions for slider hours
  const factor = hours / 24;
  const scaledSites = websites.map((s) => ({ ...s, co2: s.co2 * factor }));
  const scaledApps = apps.map((a) => ({ ...a, co2: a.co2 * factor }));

  // ✅ Identify top emitters
  const topSite = [...scaledSites].sort((a, b) => b.co2 - a.co2)[0]?.name || "No data";
  const topApp = [...scaledApps].sort((a, b) => b.co2 - a.co2)[0]?.name || "No data";

  // ✅ Dynamic eco-tips
  const totalTabs = scaledSites.length;
  const idleApps = scaledApps.filter((a) => a.co2 < 0.05).length;

  const siteTip = `💻 You have ${totalTabs} active websites open. Your top CO₂ emitter is ${topSite}.
Consider closing unused tabs or lowering video quality to save energy.`;

  const appTip = `🖥️ The most energy-consuming app is ${topApp}.
You have ${idleApps} idle background apps — close them to improve efficiency.`;

  // ✅ UI
  return (
    <div
      className="dashboard"
      style={{
        fontFamily: "Poppins, sans-serif",
        backgroundColor: "#0D1117",
        color: "#E5E7EB",
        padding: "30px",
        minHeight: "100vh",
      }}
    >
      <h1
        style={{
          textAlign: "center",
          color: "#10B981",
          fontWeight: 600,
          fontSize: "2.2rem",
          marginBottom: "10px",
        }}
      >
        🌍 Carbon AI Dashboard
      </h1>
      <p style={{ textAlign: "center", color: "#9CA3AF", marginBottom: "40px" }}>
        Track, analyze, and forecast your digital carbon footprint
      </p>

      {/* Time Range Slider */}
      <div style={{ textAlign: "center", margin: "40px 0" }}>
        <h3 style={{ fontWeight: 500, marginBottom: "10px" }}>⏱ Emission Range: Last {hours} Hours</h3>
        <Slider
          value={hours}
          onChange={(e, val) => setHours(val)}
          min={1}
          max={24}
          step={1}
          valueLabelDisplay="auto"
          sx={{
            color: "#10B981",
            width: "45%",
            margin: "auto",
          }}
        />
      </div>

      {/* Website Section */}
      <section>
        <EmissionChart data={scaledSites} title={`🌐 Website Emissions (Last ${hours}h)`} />
        <EmissionBreakdown data={scaledSites} title="Website Breakdown" />
        <EcoTip tip={siteTip} />
      </section>

      {/* App Section */}
      <section>
        <EmissionChart data={scaledApps} title={`🧩 Application Emissions (Last ${hours}h)`} />
        <EmissionBreakdown data={scaledApps} title="Application Breakdown" />
        <EcoTip tip={appTip} />
      </section>

      {/* 🌿 Clean AI Insights Section */}
<section
  style={{
    marginTop: "60px",
    background: "#111827",
    padding: "32px",
    borderRadius: "16px",
    boxShadow: "0 8px 24px rgba(0,0,0,0.4)",
  }}
>
  <h2
    style={{
      color: "#38BDF8",
      fontSize: "1.9rem",
      fontWeight: "600",
      textAlign: "center",
      marginBottom: "24px",
    }}
  >
    AI Insights
  </h2>

  <div
    style={{
      display: "flex",
      flexDirection: "column",
      gap: "16px",
      fontSize: "15.5px",
      lineHeight: "1.7",
      color: "#E5E7EB",
    }}
  >
    {aiTip
      .split(/\n+/)
      .filter((line) => line.trim())
      .map((line, i) => {
        // Strip unwanted markdown and symbols
        const cleanText = line
          .replace(/[*#_`>]/g, "")
          .replace(/^[-•\d.]+\s*/, "")
          .trim();

        return (
          <div
            key={i}
            style={{
              background: i % 2 === 0 ? "#1E293B" : "#0F172A",
              padding: "14px 18px",
              borderRadius: "10px",
              borderLeft: "4px solid #10B981",
              whiteSpace: "pre-line",
            }}
          >
            {cleanText}
          </div>
        );
      })}
  </div>
</section>


      {/* Prediction Graph */}
      <section style={{ marginTop: "50px" }}>
        <PredictionChart data={prediction} />
      </section>

      {/* Footer */}
      <footer
        style={{
          textAlign: "center",
          marginTop: "60px",
          fontSize: "14px",
          color: "#6B7280",
        }}
      >
        Made with 💚 by <span style={{ color: "#10B981" }}>Carbon AI</span>
      </footer>
    </div>
  );
};

export default App;
