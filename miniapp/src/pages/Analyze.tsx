import { AnimatePresence, motion } from "framer-motion";
import { useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { GradientButton } from "../components/GradientButton";
import { PageTransition } from "../components/PageTransition";
import { SimpleRuleEditor } from "../components/SimpleRuleEditor";
import { Card } from "../components/ui/Card";
import { PageHeader } from "../components/ui/PageHeader";
import { importJob } from "../lib/api";
import {
  DEFAULT_SIMPLE_RULES,
  simpleRulesToIcp,
  type SimpleProfileRules,
} from "../lib/simpleRules";
import { summarizeRules } from "../lib/ruleSummary";
import { haptic } from "../lib/telegram";
import styles from "./Analyze.module.css";

type Step = "upload" | "icp" | "review";

const STEPS: { id: Step; label: string; short: string }[] = [
  { id: "upload", label: "Upload export", short: "Upload" },
  { id: "icp", label: "Audience rules", short: "Rules" },
  { id: "review", label: "Review", short: "Review" },
];

export function Analyze() {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [step, setStep] = useState<Step>("upload");
  const [exportFile, setExportFile] = useState<File | null>(null);
  const [simpleRules, setSimpleRules] = useState<SimpleProfileRules>(() => ({
    ...DEFAULT_SIMPLE_RULES,
  }));
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const stepIndex = STEPS.findIndex((s) => s.id === step);
  const ruleSummary = summarizeRules(simpleRules);

  const goNext = () => {
    if (step === "upload") {
      if (!exportFile) {
        setError("Choose a .zip file");
        return;
      }
      setError("");
      setStep("icp");
      return;
    }
    if (step === "icp") {
      setStep("review");
    }
  };

  const handleFileChange = (file: File | null) => {
    setExportFile(file);
    setError("");
    if (file && !file.name.toLowerCase().endsWith(".zip")) {
      setError("File must be a .zip");
    }
  };

  const handleStart = async () => {
    if (!exportFile) {
      setError("Choose a .zip file");
      setStep("upload");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const rules = simpleRulesToIcp(simpleRules);
      const job = await importJob(exportFile, {
        rules,
        match_threshold: simpleRules.matchThreshold,
      });
      haptic("success");
      navigate(`/progress/${job.id}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to start");
      haptic("error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <PageTransition>
      <PageHeader title="Analyze" />

      <div className={styles.wizard}>
        <div className={styles.progressTrack}>
          <motion.div
            className={styles.progressFill}
            animate={{ width: `${((stepIndex + 1) / STEPS.length) * 100}%` }}
            transition={{ duration: 0.3 }}
          />
        </div>
        <div className={styles.stepTabs}>
          {STEPS.map((s, i) => (
            <button
              key={s.id}
              type="button"
              className={`${styles.stepTab} ${step === s.id ? styles.stepTabActive : ""} ${i < stepIndex ? styles.stepTabDone : ""}`}
              onClick={() => i <= stepIndex && setStep(s.id)}
              disabled={i > stepIndex}
            >
              <span className={styles.stepNum}>{i + 1}</span>
              <span className={styles.stepLabel}>{s.short}</span>
            </button>
          ))}
        </div>
      </div>

      <AnimatePresence mode="wait">
        {step === "upload" && (
          <motion.div
            key="upload"
            initial={{ opacity: 0, x: 16 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -16 }}
            className={styles.panel}
          >
            <div className={styles.guideLinkRow}>
              <Link to="/import" className={styles.guideLink}>
                How to use
              </Link>
            </div>

            <Card title="Upload">
              <input
                ref={fileInputRef}
                type="file"
                accept=".zip,application/zip"
                className={styles.fileInput}
                onChange={(e) => handleFileChange(e.target.files?.[0] ?? null)}
              />

              <button
                type="button"
                className={`${styles.filePick} ${exportFile ? styles.filePickReady : ""}`}
                onClick={() => fileInputRef.current?.click()}
              >
                <span className={styles.fileIcon} aria-hidden>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M12 21V9M7 14l5-5 5 5M4 3h16" />
                  </svg>
                </span>
                {exportFile ? (
                  <>
                    <span className={styles.fileName}>{exportFile.name}</span>
                    <span className={styles.fileMeta}>
                      {(exportFile.size / (1024 * 1024)).toFixed(1)} MB
                    </span>
                  </>
                ) : (
                  <span className={styles.filePlaceholder}>Choose .zip</span>
                )}
              </button>
            </Card>
            {error && <p className={styles.error}>{error}</p>}
            <GradientButton onClick={goNext}>Continue</GradientButton>
          </motion.div>
        )}

        {step === "icp" && (
          <motion.div
            key="icp"
            initial={{ opacity: 0, x: 16 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -16 }}
            className={styles.panel}
          >
            <SimpleRuleEditor value={simpleRules} onChange={setSimpleRules} />
            <div className={styles.actions}>
              <GradientButton variant="secondary" onClick={() => setStep("upload")}>
                Back
              </GradientButton>
              <GradientButton onClick={goNext}>Review</GradientButton>
            </div>
          </motion.div>
        )}

        {step === "review" && (
          <motion.div
            key="review"
            initial={{ opacity: 0, x: 16 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -16 }}
            className={styles.panel}
          >
            <Card title="Review">
              <div className={styles.reviewBlock}>
                <span className={styles.reviewLabel}>File</span>
                <strong className={styles.reviewValue}>{exportFile?.name || "—"}</strong>
              </div>
              <div className={styles.reviewBlock}>
                <span className={styles.reviewLabel}>Your rules</span>
                <ul className={styles.reviewList}>
                  {ruleSummary.map((line) => (
                    <li key={line}>{line}</li>
                  ))}
                </ul>
              </div>
            </Card>
            {error && <p className={styles.error}>{error}</p>}
            <div className={styles.actions}>
              <GradientButton variant="secondary" onClick={() => setStep("icp")}>
                Edit rules
              </GradientButton>
              <GradientButton loading={loading} onClick={handleStart}>
                Analyze
              </GradientButton>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </PageTransition>
  );
}
