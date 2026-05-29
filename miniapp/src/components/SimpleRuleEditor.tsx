import { motion } from "framer-motion";
import type { ReactNode } from "react";
import {
  DEFAULT_SIMPLE_RULES,
  MATCH_PRESETS,
  type SimpleProfileRules,
} from "../lib/simpleRules";
import styles from "./SimpleRuleEditor.module.css";

interface Props {
  value: SimpleProfileRules;
  onChange: (value: SimpleProfileRules) => void;
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className={styles.field}>
      <label className={styles.label}>{label}</label>
      {children}
    </div>
  );
}

export function SimpleRuleEditor({ value, onChange }: Props) {
  const patch = (partial: Partial<SimpleProfileRules>) => onChange({ ...value, ...partial });

  return (
    <div className={styles.wrap}>
      <section className={styles.section}>
        <h3 className={styles.sectionTitle}>Username</h3>

        <Field label="Contains">
          <input
            className={styles.input}
            value={value.usernameKeywords}
            onChange={(e) => patch({ usernameKeywords: e.target.value })}
          />
        </Field>

        <Field label="Exclude">
          <input
            className={styles.input}
            value={value.usernameExclude}
            onChange={(e) => patch({ usernameExclude: e.target.value })}
          />
        </Field>
      </section>

      <section className={styles.section}>
        <h3 className={styles.sectionTitle}>Threshold</h3>

        <div className={styles.presets}>
          {MATCH_PRESETS.map((p) => (
            <motion.button
              key={p.value}
              type="button"
              className={`${styles.preset} ${value.matchThreshold === p.value ? styles.presetActive : ""}`}
              onClick={() => patch({ matchThreshold: p.value })}
              whileTap={{ scale: 0.97 }}
            >
              <strong>{p.label}</strong>
              <span>{p.value}+</span>
            </motion.button>
          ))}
        </div>

        <Field label="Minimum score">
          <div className={styles.thresholdRow}>
            <input
              type="range"
              min={0}
              max={100}
              value={value.matchThreshold}
              onChange={(e) => patch({ matchThreshold: Number(e.target.value) })}
              className={styles.range}
            />
            <span className={styles.thresholdValue}>{value.matchThreshold}</span>
          </div>
        </Field>
      </section>

      <button
        type="button"
        className={styles.reset}
        onClick={() => onChange({ ...DEFAULT_SIMPLE_RULES })}
      >
        Reset
      </button>
    </div>
  );
}
