import type { ReactNode } from "react";
import { BottomNav } from "./BottomNav";
import styles from "./Layout.module.css";

export function Layout({ children, hideNav }: { children: ReactNode; hideNav?: boolean }) {
  return (
    <div className={styles.layout}>
      <main className={`${styles.main} ${hideNav ? styles.mainNoNav : ""}`}>{children}</main>
      {!hideNav && <BottomNav />}
    </div>
  );
}
