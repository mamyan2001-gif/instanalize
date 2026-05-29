import { motion } from "framer-motion";
import type { JobSummary } from "../types";
import styles from "./SummaryCard.module.css";

export function SummaryCard({ job }: { job: JobSummary }) {
  const buckets = Object.entries(job.buckets || {});
  const max = Math.max(...buckets.map(([, v]) => v), 1);

  return (
    <motion.div
      className={styles.card}
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.1 }}
    >
      <div className={styles.hero}>
        <motion.div
          className={styles.ring}
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ type: "spring", stiffness: 200, damping: 18, delay: 0.15 }}
        >
          <svg viewBox="0 0 120 120" className={styles.svg}>
            <circle cx="60" cy="60" r="52" className={styles.track} />
            <motion.circle
              cx="60"
              cy="60"
              r="52"
              className={styles.progress}
              fill="none"
              strokeWidth="8"
              strokeLinecap="round"
              strokeDasharray={327}
              initial={{ strokeDashoffset: 327 }}
              animate={{ strokeDashoffset: 327 - (327 * job.matched_percent) / 100 }}
              transition={{ duration: 1.2, ease: [0.22, 1, 0.36, 1], delay: 0.3 }}
            />
          </svg>
          <div className={styles.percent}>
            <motion.span
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.5 }}
            >
              {job.matched_percent}%
            </motion.span>
            <small>match</small>
          </div>
        </motion.div>
        <div className={styles.stats}>
          <div>
            <strong>{job.total_followers.toLocaleString()}</strong>
            <span>followers analyzed</span>
          </div>
          <div>
            <strong>{job.matched_count.toLocaleString()}</strong>
            <span>≥ {job.match_threshold} score</span>
          </div>
        </div>
      </div>

      <div className={styles.bars}>
        {buckets.map(([label, count], i) => (
          <div key={label} className={styles.barRow}>
            <span className={styles.barLabel}>{label}</span>
            <div className={styles.barTrack}>
              <motion.div
                className={styles.barFill}
                initial={{ width: 0 }}
                animate={{ width: `${(count / max) * 100}%` }}
                transition={{ delay: 0.4 + i * 0.06, duration: 0.6, ease: "easeOut" }}
              />
            </div>
            <span className={styles.barCount}>{count}</span>
          </div>
        ))}
      </div>
    </motion.div>
  );
}
