import React from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid, LabelList
} from "recharts";

const EmissionChart = ({ data, title }) => {
  const sortedData = [...data].sort((a, b) => b.co2 - a.co2);
  return (
    <div className="chart-container">
      <h2>{title}</h2>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={sortedData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="name" />
          <YAxis label={{ value: "g CO₂", angle: -90, position: "insideLeft" }} />
          <Tooltip formatter={(v) => `${v.toFixed(2)} g CO₂`} />
          <Bar dataKey="co2" fill="#4CAF50">
            <LabelList dataKey="co2" position="top" formatter={(v) => `${v.toFixed(2)} g`} />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export default EmissionChart;
