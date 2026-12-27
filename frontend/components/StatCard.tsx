interface StatCardProps {
  label: string;
  value: string;
  tone?: "default" | "positive";
}

export function StatCard({ label, value, tone = "default" }: StatCardProps) {
  return (
    <div className="rounded-card bg-gradient-to-br from-navy-deep to-navy p-6 text-white">
      <p className="text-sm text-white/70">{label}</p>
      <p className={`mt-2 text-3xl font-semibold ${tone === "positive" ? "text-positive" : "text-white"}`}>{value}</p>
    </div>
  );
}
