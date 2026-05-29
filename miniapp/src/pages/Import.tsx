import { Link } from "react-router-dom";
import { GradientButton } from "../components/GradientButton";
import { GuideTimeline } from "../components/GuideTimeline";
import { PageTransition } from "../components/PageTransition";
import { PageHeader } from "../components/ui/PageHeader";
import { FLOW_PHASES, GUIDE_BY_PHASE } from "../lib/exportGuide";
import { haptic } from "../lib/telegram";
import styles from "./Import.module.css";

function phaseStartIndex(phaseIndex: number): number {
  let n = 0;
  for (let i = 0; i < phaseIndex; i++) {
    n += GUIDE_BY_PHASE[FLOW_PHASES[i].id].length;
  }
  return n;
}

export function Import() {
  return (
    <PageTransition>
      <PageHeader title="How to use" />

      {FLOW_PHASES.map((phase, i) => (
        <section key={phase.id} className={styles.section}>
          <h2 className={styles.phaseTitle}>{phase.label}</h2>
          <GuideTimeline phase={phase.id} startIndex={phaseStartIndex(i)} />
        </section>
      ))}

      <div className={styles.footer}>
        <Link to="/analyze" onClick={() => haptic("light")} className={styles.footerLink}>
          <GradientButton>Start</GradientButton>
        </Link>
      </div>
    </PageTransition>
  );
}
