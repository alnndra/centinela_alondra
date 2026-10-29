import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import { Loader2 } from "lucide-react";
import { forwardRef, type ButtonHTMLAttributes } from "react";

import { cn } from "@/lib/utils";

export const variantesBoton = cva(
  "inline-flex select-none items-center justify-center gap-2 whitespace-nowrap rounded-control border font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-bg disabled:pointer-events-none disabled:opacity-50 [&_svg]:size-4 [&_svg]:shrink-0",
  {
    variants: {
      variant: {
        primary:
          "border-primary bg-primary text-primary-fg hover:border-primary-hover hover:bg-primary-hover",
        secondary: "border-line bg-card text-text hover:bg-chip",
        ghost: "border-transparent bg-transparent text-text hover:bg-chip",
        danger: "border-danger bg-danger text-white hover:bg-danger/90 dark:text-bg",
      },
      size: {
        sm: "h-8 px-3 text-meta",
        md: "h-9 px-3.5 text-[12.5px]",
        icon: "size-8 p-0",
      },
    },
    defaultVariants: { variant: "secondary", size: "md" },
  },
);

export interface ButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement>, VariantProps<typeof variantesBoton> {
  asChild?: boolean;
  loading?: boolean;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  (
    { className, variant, size, asChild = false, loading = false, disabled, children, ...props },
    ref,
  ) => {
    const Componente = asChild ? Slot : "button";
    return (
      <Componente
        ref={ref}
        className={cn(variantesBoton({ variant, size }), className)}
        disabled={disabled || loading}
        aria-busy={loading || undefined}
        {...props}
      >
        {asChild ? (
          children
        ) : (
          <>
            {loading && <Loader2 className="animate-spin" aria-hidden />}
            {children}
          </>
        )}
      </Componente>
    );
  },
);
Button.displayName = "Button";
