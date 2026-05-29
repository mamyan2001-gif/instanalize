import { motion } from "framer-motion";
import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { GradientButton } from "../components/GradientButton";
import { PageTransition } from "../components/PageTransition";
import { getJob } from "../lib/api";
import { haptic } from "../lib/telegram";
import type { JobSummary } from "../types";
import styles from "./Progress.module.css";

const PHASES = [
  { min: 0, label: "Starting" },
  { min: 10, label: "Reading export" },
  { min: 25, label: "Scoring usernames" },
  { min: 95, label: "Finishing" },
];

function getPhase(progress: number) {
  let current = PHASES[0];
  for (const p of PHASES) {
    if (progress >= p.min) current = p;
  }
  return current;
}

export function Progress() {
  const { jobId } = useParams<{ jobId: string }>();
  const navigate = useNavigate();
  const [job, setJob] = useState<JobSummary | null>(null);

  useEffect(() => {
    const id = Number(jobId);
    if (!id) return;

    const poll = async () => {
      try {
        const data = await getJob(id);
        setJob(data);
        if (data.status === "completed") {
          haptic("success");
          navigate(`/results/${id}`, { replace: true });
        } else if (data.status === "failed") {
          haptic("error");
        }
      } catch {
        /* retry */
      }
    };

    poll();
    const t = setInterval(poll, 1500);
    return () => clearInterval(t);
  }, [jobId, navigate]);

  const progress = job?.progress ?? 0;
  const phase = useMemo(() => getPhase(progress), [progress]);

  return (
    <PageTransition>
      <div className={styles.wrap}>
        <div className={styles.center}>
          <motion.div
            className={styles.ring}
            animate={{ rotate: 360 }}
            transition={{ duration: 2.5, repeat: Infinity, ease: "linear" }}
          />

          <h1 className={styles.title}>@{job?.target_username || "…"}</h1>
          <p className={styles.phase}>
            {job?.status === "failed"
              ? job.error_message || "Failed"
              : phase.label}
          </p>

          <div className={styles.bar}>
            <motion.div
              className={styles.fill}
              initial={{ width: 0 }}
              animate={{ width: `${progress}%` }}
              transition={{ ease: "easeOut" }}
            />
          </div>
          <div className={styles.percentRow}>
            <span className={styles.percent}>{progress}%</span>
            {job?.total_followers ? (
              <span className={styles.meta}>
                {job.total_followers.toLocaleString()} usernames
              </span>
            ) : null}
          </div>
        </div>

        {job?.status === "failed" && (
          <GradientButton variant="secondary" onClick={() => navigate("/analyze")}>
            Try again
          </GradientButton>
        )}
      </div>
    </PageTransition>
  );
}
