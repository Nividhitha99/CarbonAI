import React from "react";
import {
  LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer,
} from "recharts";

const PredictionChart = ({ data }) => {
  if (!data || data.length === 0)
    return <p style={{ textAlign: "center", color: "#ccc" }}>No prediction data available.</p>;

  return (
    <div style={{
      background: "#16222A",
      padding: "20px",
      borderRadius: "12px",
      marginTop: "30px",
    }}>
      <h2 style={{ color: "#4CAF50", textAlign: "center" }}>📈 Emission Forecast (Next 7 Days)</h2>

      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#444" />
          <XAxis
            dataKey="timestamp"
            tickFormatter={(v) => new Date(v).toLocaleDateString("en-US", { day: "numeric" })}
            stroke="#aaa"
          />
          <YAxis
            stroke="#aaa"
            label={{
              value: "Predicted CO₂ (g/min)",
              angle: -90,
              position: "insideLeft",
              fill: "#aaa",
            }}
          />
          <Tooltip
            labelFormatter={(v) =>
              new Date(v).toLocaleString("en-US", { hour: "2-digit", minute: "2-digit", month: "short", day: "numeric" })
            }
          />
          <Line
            type="monotone"
            dataKey="predicted_co2"
            stroke="#4CAF50"
            strokeWidth={2}
            dot={false}
            activeDot={{ r: 5, stroke: "#fff" }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

export default PredictionChart;
