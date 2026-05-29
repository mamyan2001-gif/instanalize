import { motion } from "framer-motion";
import { GUIDE_BY_PHASE, type FlowPhaseId } from "../lib/exportGuide";
import { GuideStepIcon } from "./GuideStepIcon";
import styles from "./GuideTimeline.module.css";

interface Props {
  phase: FlowPhaseId;
  startIndex?: number;
}

export function GuideTimeline({ phase, startIndex = 0 }: Props) {
  const steps = GUIDE_BY_PHASE[phase];

  return (
    <ol className={styles.list}>
      {steps.map((step, i) => (
        <motion.li
          key={step.id}
          className={styles.item}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * 0.05, duration: 0.25 }}
        >
          <div className={styles.rail}>
            <span className={styles.index}>{startIndex + i + 1}</span>
            {i < steps.length - 1 ? <span className={styles.line} aria-hidden /> : null}
          </div>
          <GuideStepIcon name={step.icon} />
          <div className={styles.content}>
            <strong className={styles.title}>{step.title}</strong>
            <p className={styles.body}>{step.body}</p>
          </div>
        </motion.li>
      ))}
    </ol>
  );
}
