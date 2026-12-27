interface StatCardProps {
  label: string;
  value: string;
  tone?: "default" | "positive";
}

export function StatCard({ label, value, tone = "default" }: StatCardProps) {
  return (
    <div className="rounded-card border-t-2 border-gold bg-navy-deep p-6 text-white">
      <p className="text-sm uppercase tracking-wide text-white/60">{label}</p>
      <p className={`mt-2 text-3xl font-semibold ${tone === "positive" ? "text-positive" : "text-white"}`}>{value}</p>
    </div>
  );
}
