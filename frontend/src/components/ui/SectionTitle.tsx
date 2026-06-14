export function SectionTitle({ children }: { children: React.ReactNode }) {
  return (
    <h2 className="text-[14px] font-semibold uppercase tracking-[0.5px] text-text-muted">
      {children}
    </h2>
  );
}
