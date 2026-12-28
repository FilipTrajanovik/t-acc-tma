"use client";

import { useMemo, useState } from "react";
import { Card } from "@/components/Card";

const ANNUAL_GROWTH_RATE = 0.08;
const PROJECTION_YEARS = 15;
const MIN_MONTHLY = 0;
const MAX_MONTHLY = 1000;
const STEP_MONTHLY = 25;
const DEFAULT_MONTHLY = 200;

function projectedValue(startDollars: number, monthlyContribution: number, months: number): number {
  const monthlyRate = ANNUAL_GROWTH_RATE / 12;
  const growthOnStart = startDollars * Math.pow(1 + monthlyRate, months);
  const growthOnContributions =
    monthlyRate === 0
      ? monthlyContribution * months
      : monthlyContribution * ((Math.pow(1 + monthlyRate, months) - 1) / monthlyRate);
  return growthOnStart + growthOnContributions;
}

function formatCompact(value: number, currency: string): string {
  if (value >= 1000) {
    return `${currency === "USD" ? "$" : ""}${(value / 1000).toFixed(value >= 10000 ? 0 : 1)}K`;
  }
  return new Intl.NumberFormat("en-US", { style: "currency", currency }).format(value);
}

function formatFull(value: number, currency: string): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency, maximumFractionDigits: 0 }).format(value);
}

export function GrowthProjection({
  startBalanceCents,
  currency,
}: {
  startBalanceCents: number;
  currency: string;
}) {
  const [monthly, setMonthly] = useState(DEFAULT_MONTHLY);
  const startDollars = startBalanceCents / 100;

  const yearlyValues = useMemo(
    () =>
      Array.from({ length: PROJECTION_YEARS }, (_, index) => {
        const year = index + 1;
        return { year, value: projectedValue(startDollars, monthly, year * 12) };
      }),
    [startDollars, monthly],
  );

  const maxValue = Math.max(...yearlyValues.map((point) => point.value), 1);
  const niceMax = Math.ceil(maxValue / 1000) * 1000 || 1000;
  const gridLines = [1, 0.66, 0.33];

  const tenYear = yearlyValues[9]?.value ?? 0;
  const fifteenYear = yearlyValues[14]?.value ?? 0;

  return (
    <Card className="space-y-5">
      <div>
        <h2 className="font-medium text-navy-deep">Portfolio growth projection</h2>
        <p className="text-xs text-text-muted">
          Illustrative only, assuming an {Math.round(ANNUAL_GROWTH_RATE * 100)}% average annual return — not a
          guarantee.
        </p>
      </div>

      <div>
        <div className="relative h-40">
          {gridLines.map((fraction) => (
            <div
              key={fraction}
              className="absolute left-0 right-0 flex items-center gap-2 border-t border-dashed border-beige"
              style={{ bottom: `${fraction * 100}%` }}
            >
              <span className="-translate-y-1/2 bg-white pr-1 text-[10px] text-text-muted">
                {formatCompact(niceMax * fraction, currency)}
              </span>
            </div>
          ))}

          <div className="flex h-full items-end gap-1 pl-8">
            {yearlyValues.map(({ year, value }) => (
              <div key={year} className="flex flex-1 flex-col items-center justify-end">
                <div
                  className="gold-bar w-full rounded-t-sm"
                  style={{ height: `${Math.max((value / niceMax) * 100, 2)}%` }}
                  title={`Year ${year}: ${formatFull(value, currency)}`}
                />
              </div>
            ))}
          </div>
        </div>
      </div>

      <div>
        <div className="mb-1 flex items-center justify-between text-xs text-text-muted">
          <span>Monthly contribution</span>
          <span className="font-medium text-navy-deep">{formatFull(monthly, currency)}/mo</span>
        </div>
        <input
          type="range"
          min={MIN_MONTHLY}
          max={MAX_MONTHLY}
          step={STEP_MONTHLY}
          value={monthly}
          onChange={(e) => setMonthly(Number(e.target.value))}
          className="gold-slider w-full"
        />
      </div>

      <div className="grid grid-cols-2 gap-3">
        <div className="rounded-control bg-surface-muted p-3 text-center">
          <p className="text-xs text-text-muted">In 10 years</p>
          <p className="text-gold-gradient font-display text-lg font-semibold">{formatFull(tenYear, currency)}</p>
        </div>
        <div className="rounded-control bg-surface-muted p-3 text-center">
          <p className="text-xs text-text-muted">In 15 years</p>
          <p className="text-gold-gradient font-display text-lg font-semibold">{formatFull(fifteenYear, currency)}</p>
        </div>
      </div>
    </Card>
  );
}
