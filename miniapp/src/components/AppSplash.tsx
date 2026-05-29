import { motion } from "framer-motion";
import { BrandLogo } from "./BrandLogo";
import styles from "./AppSplash.module.css";

export function AppSplash() {
  return (
    <motion.div
      className={styles.splash}
      initial={{ opacity: 1 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }}
      role="status"
      aria-live="polite"
      aria-label="Loading Instanalize"
    >
      <motion.div
        className={styles.ring}
        animate={{ rotate: 360 }}
        transition={{ duration: 1.1, repeat: Infinity, ease: "linear" }}
        aria-hidden
      />
      <BrandLogo size="lg" />
    </motion.div>
  );
}
