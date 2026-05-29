import { animate, motion, useMotionValue, type PanInfo } from "framer-motion";
import { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { haptic } from "../lib/telegram";
import type { JobSummary } from "../types";
import styles from "./SwipeableJobRow.module.css";

const DELETE_WIDTH = 80;
const OPEN_THRESHOLD = DELETE_WIDTH * 0.35;
const DELETE_THRESHOLD = DELETE_WIDTH * 0.85;

interface Props {
  job: JobSummary;
  index: number;
  onDelete: (id: number) => Promise<void>;
}

export function SwipeableJobRow({ job, index, onDelete }: Props) {
  const navigate = useNavigate();
  const x = useMotionValue(0);
  const [deleting, setDeleting] = useState(false);
  const dragged = useRef(false);

  const openRow = () =>
    animate(x, -DELETE_WIDTH, { type: "spring", stiffness: 400, damping: 32 });
  const closeRow = () => animate(x, 0, { type: "spring", stiffness: 400, damping: 32 });

  const handleDelete = async () => {
    if (deleting) return;
    setDeleting(true);
    haptic("warning");
    try {
      await onDelete(job.id);
      haptic("success");
    } catch {
      haptic("error");
      setDeleting(false);
      closeRow();
    }
  };

  const handleDragEnd = (_: unknown, info: PanInfo) => {
    const offset = info.offset.x;
    if (offset <= -DELETE_THRESHOLD) {
      void handleDelete();
      return;
    }
    if (offset <= -OPEN_THRESHOLD) {
      openRow();
    } else {
      closeRow();
    }
    setTimeout(() => {
      dragged.current = false;
    }, 50);
  };

  const openResults = () => {
    const path =
      job.status === "completed" ? `/results/${job.id}` : `/progress/${job.id}`;
    haptic("light");
    navigate(path);
  };

  return (
    <motion.li
      className={styles.item}
      layout
      initial={{ opacity: 0, x: -8 }}
      animate={{
        opacity: deleting ? 0 : 1,
        height: deleting ? 0 : "auto",
        marginBottom: deleting ? 0 : 8,
      }}
      exit={{ opacity: 0, x: -48, height: 0, marginBottom: 0 }}
      transition={{ delay: index * 0.03, layout: { duration: 0.22 } }}
    >
      <div className={styles.track}>
        <button
          type="button"
          className={styles.deleteBtn}
          onClick={() => void handleDelete()}
          disabled={deleting}
          aria-label={`Delete @${job.target_username}`}
        >
          {deleting ? "…" : "Delete"}
        </button>

        <motion.div
          className={styles.content}
          style={{ x }}
          drag="x"
          dragConstraints={{ left: -DELETE_WIDTH, right: 0 }}
          dragElastic={0.12}
          onDragStart={() => {
            dragged.current = true;
          }}
          onDragEnd={handleDragEnd}
          onClick={() => {
            if (dragged.current) return;
            if (Math.abs(x.get()) > 8) {
              closeRow();
              return;
            }
            openResults();
          }}
        >
          <div className={styles.jobCard}>
            <span className={styles.handle}>@{job.target_username}</span>
            {job.status === "completed" && (
              <span className={styles.match}>{job.matched_percent}% match</span>
            )}
          </div>
        </motion.div>
      </div>
    </motion.li>
  );
}
