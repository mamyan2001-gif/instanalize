import { motion } from "framer-motion";
import styles from "./FilterBar.module.css";

const SCORE_PRESETS = [
  { label: "All", value: 0 },
  { label: "50+", value: 50 },
  { label: "70+", value: 70 },
  { label: "85+", value: 85 },
] as const;

interface Props {
  minScore: number;
  onMinScoreChange: (v: number) => void;
  search: string;
  onSearchChange: (v: string) => void;
}

export function FilterBar({ minScore, onMinScoreChange, search, onSearchChange }: Props) {
  return (
    <motion.div
      className={styles.bar}
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <div className={styles.searchWrap}>
        <span className={styles.searchIcon} aria-hidden>
          ⌕
        </span>
        <input
          type="search"
          placeholder="@username"
          value={search}
          onChange={(e) => onSearchChange(e.target.value)}
          className={styles.search}
        />
      </div>

      <div className={styles.filterSection}>
        <div className={styles.chips}>
          {SCORE_PRESETS.map((p) => (
            <button
              key={p.value}
              type="button"
              className={`${styles.chip} ${minScore === p.value ? styles.chipActive : ""}`}
              onClick={() => onMinScoreChange(p.value)}
            >
              {p.label}
            </button>
          ))}
        </div>
        <div className={styles.sliderWrap}>
          <input
            type="range"
            min={0}
            max={100}
            value={minScore}
            onChange={(e) => onMinScoreChange(Number(e.target.value))}
            className={styles.range}
          />
          <span className={styles.sliderValue}>{minScore}</span>
        </div>
      </div>
    </motion.div>
  );
}
