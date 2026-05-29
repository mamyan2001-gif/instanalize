import { AnimatePresence, motion } from "framer-motion";
import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { BrandLogo } from "../components/BrandLogo";
import { ExportTipCard } from "../components/ExportTipCard";
import { GradientButton } from "../components/GradientButton";
import { PageTransition } from "../components/PageTransition";
import { SwipeableJobRow } from "../components/SwipeableJobRow";
import { Card } from "../components/ui/Card";
import { deleteJob, listJobs } from "../lib/api";
import { haptic } from "../lib/telegram";
import type { JobSummary } from "../types";
import styles from "./Home.module.css";

export function Home() {
  const [jobs, setJobs] = useState<JobSummary[]>([]);
  const [loading, setLoading] = useState(true);

  const loadJobs = useCallback(() => {
    setLoading(true);
    return listJobs()
      .then(setJobs)
      .catch(() => setJobs([]))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    loadJobs();
  }, [loadJobs]);

  const handleDelete = async (id: number) => {
    await deleteJob(id);
    setJobs((prev) => prev.filter((j) => j.id !== id));
  };

  const visibleJobs = useMemo(
    () => jobs.filter((j) => j.status !== "failed"),
    [jobs]
  );

  const stats = useMemo(() => {
    const completed = jobs.filter((j) => j.status === "completed");
    const totalAnalyzed = completed.reduce((s, j) => s + j.total_followers, 0);
    const avgMatch =
      completed.length > 0
        ? Math.round(
            completed.reduce((s, j) => s + j.matched_percent, 0) / completed.length
          )
        : 0;
    return { completed: completed.length, totalAnalyzed, avgMatch };
  }, [jobs]);

  return (
    <PageTransition>
      <div className={styles.page}>
        <header className={styles.hero}>
          <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>
            <BrandLogo size="lg" />
          </motion.div>
        </header>

        <ExportTipCard />

        <Link to="/analyze" className={styles.startLink} onClick={() => haptic("light")}>
          <GradientButton>Start</GradientButton>
        </Link>

        <div className={styles.statGrid}>
          <div className={styles.stat}>
            <strong>{stats.completed}</strong>
            <span>Completed</span>
          </div>
          <div className={styles.stat}>
            <strong>{stats.totalAnalyzed.toLocaleString()}</strong>
            <span>Usernames scored</span>
          </div>
          <div className={styles.stat}>
            <strong>{stats.avgMatch ? `${stats.avgMatch}%` : "—"}</strong>
            <span>Avg match</span>
          </div>
        </div>

        <section className={styles.section}>
          <h2 className={styles.sectionTitle}>Recent analyses</h2>

          <div className={styles.sectionBody}>
            {loading && (
              <Card>
                <p className={styles.muted}>Loading your analyses…</p>
              </Card>
            )}

            <ul className={styles.list}>
              <AnimatePresence mode="popLayout">
                {visibleJobs.map((job, i) => (
                  <SwipeableJobRow key={job.id} job={job} index={i} onDelete={handleDelete} />
                ))}
              </AnimatePresence>
            </ul>
          </div>
        </section>
      </div>
    </PageTransition>
  );
}
