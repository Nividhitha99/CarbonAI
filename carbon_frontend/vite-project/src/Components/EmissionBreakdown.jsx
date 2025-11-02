import React from "react";

const EmissionBreakdown = ({ data, title }) => {
  const total = data.reduce((sum, item) => sum + item.co2, 0);
  const sorted = [...data].sort((a, b) => b.co2 - a.co2);

  return (
    <div style={{ marginTop: "32px" }}>
      <h3
        style={{
          marginBottom: "12px",
          color: "#22D3EE",
          fontWeight: 600,
          borderBottom: "1px solid #1F2937",
          paddingBottom: "4px",
          fontSize: "1.1rem",
        }}
      >
        {title}
      </h3>

      <div
        style={{
          background: "#0F172A",
          borderRadius: "10px",
          padding: "10px 16px",
          boxShadow: "0 2px 6px rgba(0,0,0,0.25)",
        }}
      >
        {/* Header */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 120px 70px",
            fontWeight: 500,
            color: "#9CA3AF",
            borderBottom: "1px solid #1E293B",
            paddingBottom: "4px",
            fontSize: "14px",
          }}
        >
          <span>Process / Application</span>
          <span style={{ textAlign: "right" }}>Emissions</span>
          <span style={{ textAlign: "right" }}>Share</span>
        </div>

        {/* Rows */}
        {sorted.map((item, idx) => (
          <div
            key={idx}
            style={{
              display: "grid",
              gridTemplateColumns: "1fr 120px 70px",
              alignItems: "center",
              padding: "4px 0",
              borderBottom: "1px solid rgba(255,255,255,0.04)",
              color: "#E5E7EB",
              fontSize: "13.5px",
            }}
          >
            <span>{item.name}</span>
            <span style={{ textAlign: "right" }}>
              {item.co2.toFixed(2)} g CO₂
            </span>
            <span style={{ textAlign: "right", color: "#9CA3AF" }}>
              {((item.co2 / total) * 100).toFixed(1)}%
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};

export default EmissionBreakdown;
