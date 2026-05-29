import { AnimatePresence, motion } from "framer-motion";
import { useCallback, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { FilterBar } from "../components/FilterBar";
import { FollowerRow } from "../components/FollowerRow";
import { GradientButton } from "../components/GradientButton";
import { PageTransition } from "../components/PageTransition";
import { SummaryCard } from "../components/SummaryCard";
import { exportCsvUrl, getFollowers, getJob } from "../lib/api";
import { getInitData, haptic } from "../lib/telegram";
import type { Follower, JobSummary } from "../types";
import styles from "./Results.module.css";

const TOP_N = 10;
const PAGE_SIZE_EXPANDED = 30;

export function Results() {
  const navigate = useNavigate();
  const { jobId } = useParams<{ jobId: string }>();
  const id = Number(jobId);
  const [job, setJob] = useState<JobSummary | null>(null);
  const [followers, setFollowers] = useState<Follower[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [expanded, setExpanded] = useState(false);
  const [minScore, setMinScore] = useState(0);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);

  const loadFollowers = useCallback(async () => {
    if (!id) return;
    setLoading(true);
    try {
      const data = await getFollowers(id, {
        page,
        page_size: expanded ? PAGE_SIZE_EXPANDED : TOP_N,
        min_score: minScore,
        search: search || undefined,
      });
      setFollowers((prev) => (page === 1 ? data.items : [...prev, ...data.items]));
      setTotal(data.total);
    } finally {
      setLoading(false);
    }
  }, [id, page, minScore, search, expanded]);

  useEffect(() => {
    if (!id) return;
    getJob(id).then(setJob);
  }, [id]);

  useEffect(() => {
    setPage(1);
    setFollowers([]);
    setExpanded(false);
  }, [minScore, search]);

  useEffect(() => {
    loadFollowers();
  }, [loadFollowers]);

  const handleExpand = () => {
    haptic("light");
    setExpanded(true);
    setPage(1);
    setFollowers([]);
  };

  const handleCollapse = () => {
    haptic("light");
    setExpanded(false);
    setPage(1);
    setFollowers([]);
  };

  const handleDone = () => {
    haptic("success");
    navigate("/");
  };

  const handleExport = async () => {
    const url = exportCsvUrl(id);
    const headers: Record<string, string> = {};
    const initData = getInitData();
    if (initData) headers["X-Telegram-Init-Data"] = initData;

    try {
      const res = await fetch(url, { headers });
      if (!res.ok) {
        const text = await res.text();
        let message = "Export failed";
        try {
          const parsed = JSON.parse(text) as { detail?: string };
          if (parsed.detail) message = parsed.detail;
        } catch {
          if (text) message = text;
        }
        throw new Error(message);
      }
      const blob = await res.blob();
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `instanalize_${job?.target_username || id}.csv`;
      a.click();
      URL.revokeObjectURL(a.href);
      haptic("success");
    } catch {
      haptic("error");
    }
  };

  const hasMore = expanded && followers.length < total;
  const hiddenCount = Math.max(0, total - TOP_N);
  const showExpand = !expanded && !loading && hiddenCount > 0;
  const topFollowers = followers.slice(0, TOP_N);
  const restFollowers = expanded ? followers.slice(TOP_N) : [];

  return (
    <PageTransition>
      <header className={styles.header}>
        <h1>@{job?.target_username}</h1>
        <GradientButton variant="ghost" onClick={handleExport}>
          Export CSV
        </GradientButton>
      </header>

      {job && <SummaryCard job={job} />}

      <FilterBar
        minScore={minScore}
        onMinScoreChange={setMinScore}
        search={search}
        onSearchChange={setSearch}
      />

      <p className={styles.count}>
        {total.toLocaleString()} profiles {minScore > 0 ? `≥ ${minScore} score` : ""}
      </p>

      <section className={styles.section}>
        <h2 className={styles.sectionTitle}>Top {Math.min(TOP_N, total || TOP_N)} matches</h2>
        <ul className={styles.list}>
          {topFollowers.map((f, i) => (
            <FollowerRow key={f.id} follower={f} index={i} />
          ))}
        </ul>
        {loading && topFollowers.length === 0 && <p className={styles.muted}>Loading…</p>}
      </section>

      {showExpand && (
        <motion.button
          type="button"
          className={styles.expandBtn}
          onClick={handleExpand}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          whileTap={{ scale: 0.98 }}
        >
          <span className={styles.expandLabel}>
            Show all ({hiddenCount.toLocaleString()} more)
          </span>
        </motion.button>
      )}

      <AnimatePresence>
        {expanded && (
          <motion.section
            className={styles.section}
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
          >
            <div className={styles.sectionHead}>
              <h2 className={styles.sectionTitle}>All profiles</h2>
              <button type="button" className={styles.collapseBtn} onClick={handleCollapse}>
                Show top {TOP_N} only
              </button>
            </div>
            <ul className={styles.list}>
              {restFollowers.map((f, i) => (
                <FollowerRow key={f.id} follower={f} index={i + TOP_N} />
              ))}
            </ul>
            {loading && restFollowers.length === 0 && total > TOP_N && (
              <p className={styles.muted}>Loading…</p>
            )}
            {hasMore && !loading && (
              <GradientButton variant="secondary" onClick={() => setPage((p) => p + 1)}>
                Load more
              </GradientButton>
            )}
          </motion.section>
        )}
      </AnimatePresence>

      <footer className={styles.doneFooter}>
        <GradientButton onClick={handleDone}>Done</GradientButton>
      </footer>
    </PageTransition>
  );
}
