import type { HTMLAttributes } from "react";
import styles from "./BrandLogo.module.css";

type Props = HTMLAttributes<HTMLHeadingElement> & {
  size?: "md" | "lg";
};

export function BrandLogo({ size = "md", className, ...props }: Props) {
  return (
    <h1
      className={`${styles.logo} ${size === "lg" ? styles.lg : styles.md} ${className ?? ""}`}
      {...props}
    >
      <span>Inst</span>analize
    </h1>
  );
}
