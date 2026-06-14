interface StatsCardProps {
  label: string;
  value: string | number;
  sub?: string;
}

export function StatsCard({ label, value, sub }: StatsCardProps) {
  return (
    <div className="rounded-[16px] border border-border-default bg-bg-surface p-6">
      <p className="text-[13px] text-text-secondary">{label}</p>
      <p className="mt-1 text-[24px] font-semibold leading-none tracking-tight text-text-primary">{value}</p>
      {sub && <p className="mt-1 text-[13px] text-text-muted">{sub}</p>}
    </div>
  );
}
