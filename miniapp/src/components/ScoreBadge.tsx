import { motion } from "framer-motion";
import styles from "./ScoreBadge.module.css";

export function ScoreBadge({ score }: { score: number }) {
  const tier =
    score >= 90 ? "excellent" : score >= 70 ? "good" : score >= 50 ? "mid" : score >= 30 ? "low" : "poor";

  return (
    <motion.span
      className={`${styles.badge} ${styles[tier]}`}
      initial={{ scale: 0.8 }}
      animate={{ scale: 1 }}
      transition={{ type: "spring", stiffness: 400, damping: 20 }}
    >
      {Math.round(score)}
    </motion.span>
  );
}
