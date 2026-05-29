import { motion } from "framer-motion";
import styles from "./Avatar.module.css";

interface Props {
  src: string | null;
  username: string;
  size?: number;
}

export function Avatar({ src, username, size = 44 }: Props) {
  const initial = username.charAt(0).toUpperCase();
  return (
    <motion.div
      className={styles.wrap}
      style={{ width: size, height: size }}
      initial={{ scale: 0.9, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      transition={{ type: "spring", stiffness: 300, damping: 22 }}
    >
      {src ? (
        <img src={src} alt="" className={styles.img} loading="lazy" />
      ) : (
        <div className={styles.fallback}>{initial}</div>
      )}
      <div className={styles.ring} />
    </motion.div>
  );
}
