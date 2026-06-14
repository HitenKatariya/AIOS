type BadgeVariant = "success" | "danger" | "warning" | "read" | "write" | "admin" | "default";

const colors: Record<BadgeVariant, string> = {
  success: "bg-success/10 text-success",
  danger: "bg-danger/10 text-danger",
  warning: "bg-warning/10 text-warning",
  read: "bg-read/10 text-read",
  write: "bg-write/10 text-write",
  admin: "bg-admin/10 text-admin",
  default: "bg-border-default text-text-secondary",
};

export function Badge({ variant = "default", children }: { variant?: BadgeVariant; children: React.ReactNode }) {
  return (
    <span className={`inline-flex items-center rounded-[9999px] px-2 py-[1px] text-[12px] font-medium leading-4 ${colors[variant]}`}>
      {children}
    </span>
  );
}
