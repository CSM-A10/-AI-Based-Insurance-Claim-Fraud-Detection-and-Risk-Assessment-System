"use client";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Cell,
  AreaChart,
  Area,
} from "recharts";
import { Empty } from "./ui";
export function Chart({
  data,
  kind = "bar",
  signed = false,
}: {
  data: { name: string; value: number }[];
  kind?: "bar" | "area";
  signed?: boolean;
}) {
  if (!data.length)
    return (
      <Empty
        title="No data to chart yet"
        text="Recorded activity will appear here."
      />
    );
  return (
    <div
      className="chart"
      role="img"
      aria-label={data.map((d) => `${d.name}: ${d.value}`).join(", ")}
    >
      <ResponsiveContainer width="100%" height="100%">
        {kind === "area" ? (
          <AreaChart data={data}>
            <defs>
              <linearGradient id="chartFill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#c69a36" stopOpacity={0.25} />
                <stop offset="100%" stopColor="#c69a36" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid
              strokeDasharray="3 5"
              vertical={false}
              stroke="#ece9df"
            />
            <XAxis
              dataKey="name"
              tick={{ fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              allowDecimals={false}
              width={35}
              tick={{ fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip />
            <Area
              dataKey="value"
              stroke="#aa812c"
              fill="url(#chartFill)"
              strokeWidth={2}
              isAnimationActive={false}
            />
          </AreaChart>
        ) : (
          <BarChart
            data={data}
            layout={signed ? "vertical" : "horizontal"}
            margin={{ left: signed ? 70 : 0 }}
          >
            <CartesianGrid
              strokeDasharray="3 5"
              vertical={false}
              stroke="#ece9df"
            />
            <XAxis
              type={signed ? "number" : "category"}
              dataKey={signed ? undefined : "name"}
              tick={{ fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              type={signed ? "category" : "number"}
              dataKey={signed ? "name" : undefined}
              tick={{ fontSize: 11 }}
              allowDecimals={signed}
              width={signed ? 100 : 30}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip />
            <Bar
              dataKey="value"
              radius={[4, 4, 0, 0]}
              maxBarSize={38}
              isAnimationActive={false}
            >
              {data.map((d, i) => (
                <Cell
                  key={i}
                  fill={
                    signed && d.value < 0
                      ? "#8c9e92"
                      : ["#c69a36", "#e0cd9e", "#a99466", "#807558"][i % 4]
                  }
                />
              ))}
            </Bar>
          </BarChart>
        )}
      </ResponsiveContainer>
    </div>
  );
}
