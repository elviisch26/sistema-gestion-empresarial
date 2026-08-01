import { type ReactNode } from "react";
import { cn } from "../../lib/utils";

interface KPICardProps {
  icon: ReactNode;
  label: string;
  value: string;
  trend?: {
    direction: "up" | "down";
    text: string;
  };
  isLoading?: boolean;
}

export default function KPICard({ icon, label, value, trend, isLoading }: KPICardProps) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-card transition-shadow hover:shadow-dropdown">
      {isLoading ? (
        <div className="space-y-3 animate-pulse">
          <div className="h-10 w-10 rounded-lg bg-gray-200" />
          <div className="h-4 w-24 rounded bg-gray-200" />
          <div className="h-6 w-32 rounded bg-gray-200" />
        </div>
      ) : (
        <>
          <div className="mb-3 flex h-10 w-10 items-center justify-center rounded-lg bg-primary-50 text-primary-500">
            {icon}
          </div>
          <p className="text-sm font-medium text-gray-500">{label}</p>
          <p className="mt-1 text-2xl font-bold text-gray-900">{value}</p>
          {trend && (
            <div className="mt-2 flex items-center gap-1 text-xs">
              <svg
                className={cn(
                  "h-3 w-3",
                  trend.direction === "up" ? "text-success" : "text-danger"
                )}
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d={
                    trend.direction === "up"
                      ? "M5 10l7-7 7 7"
                      : "M19 14l-7 7-7-7"
                  }
                />
              </svg>
              <span
                className={cn(
                  trend.direction === "up" ? "text-success" : "text-danger"
                )}
              >
                {trend.text}
              </span>
            </div>
          )}
        </>
      )}
    </div>
  );
}
