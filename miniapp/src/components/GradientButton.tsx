import { motion } from "framer-motion";
import type { ButtonHTMLAttributes, ReactNode } from "react";
import { haptic } from "../lib/telegram";
import styles from "./GradientButton.module.css";

interface Props
  extends Omit<
    ButtonHTMLAttributes<HTMLButtonElement>,
    "onDrag" | "onDragStart" | "onDragEnd" | "onAnimationStart" | "onAnimationEnd"
  > {
  children: ReactNode;
  variant?: "primary" | "secondary" | "ghost";
  loading?: boolean;
  loadingLabel?: string;
}

export function GradientButton({
  children,
  variant = "primary",
  loading,
  loadingLabel,
  disabled,
  onClick,
  className = "",
  ...rest
}: Props) {
  return (
    <motion.button
      type="button"
      className={`${styles.btn} ${styles[variant]} ${className}`}
      disabled={disabled || loading}
      whileTap={{ scale: disabled ? 1 : 0.97 }}
      transition={{ type: "spring", stiffness: 400, damping: 25 }}
      onClick={(e) => {
        haptic("light");
        onClick?.(e);
      }}
      {...rest}
    >
      {loading ? (
        <>
          <span className={styles.spinner} />
          {loadingLabel ? <span>{loadingLabel}</span> : null}
        </>
      ) : (
        children
      )}
    </motion.button>
  );
}
