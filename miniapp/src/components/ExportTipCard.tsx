import { Link } from "react-router-dom";
import styles from "./ExportTipCard.module.css";

export function ExportTipCard() {
  return (
    <Link to="/import" className={styles.card}>
      <span className={styles.title}>How to use</span>
      <span className={styles.arrow} aria-hidden>
        →
      </span>
    </Link>
  );
}
