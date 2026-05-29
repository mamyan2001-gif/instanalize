import type { ReactNode } from "react";
import styles from "./Card.module.css";

export function Card({
  children,
  title,
  flush,
  className = "",
}: {
  children: ReactNode;
  title?: string;
  flush?: boolean;
  className?: string;
}) {
  return (
    <div className={`${styles.card} ${flush ? styles.cardFlush : ""} ${className}`.trim()}>
      {title && <h3 className={styles.cardTitle}>{title}</h3>}
      <div className={title ? styles.cardBody : styles.cardBodyOnly}>{children}</div>
    </div>
  );
}
