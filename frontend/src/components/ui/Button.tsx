type ButtonVariant = "primary" | "secondary" | "danger" | "ghost";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
}

const styles: Record<ButtonVariant, string> = {
  primary: "bg-border-hover text-text-primary hover:brightness-125",
  secondary: "bg-transparent text-text-secondary border border-border-default hover:border-border-hover hover:text-text-primary",
  danger: "bg-danger text-white hover:brightness-110",
  ghost: "bg-transparent text-text-secondary hover:text-text-primary",
};

export function Button({ variant = "secondary", className = "", children, ...props }: ButtonProps) {
  return (
    <button
      className={`inline-flex items-center justify-center rounded-[8px] px-[14px] py-[6px] text-[13px] font-medium leading-none transition-all duration-150 disabled:opacity-40 disabled:pointer-events-none ${styles[variant]} ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}
