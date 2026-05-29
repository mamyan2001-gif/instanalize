import { NavLink } from "react-router-dom";
import { haptic } from "../lib/telegram";
import styles from "./BottomNav.module.css";

const items = [
  { to: "/", label: "Home", icon: "home" },
  { to: "/import", label: "Guide", icon: "guide" },
  { to: "/analyze", label: "Analyze", icon: "scan" },
] as const;

function NavIcon({ type }: { type: (typeof items)[number]["icon"] }) {
  switch (type) {
    case "home":
      return (
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <path d="M3 10.5L12 3l9 7.5V20a1 1 0 01-1 1h-5v-6H9v6H4a1 1 0 01-1-1v-9.5z" />
        </svg>
      );
    case "guide":
      return (
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <path d="M4 19h16M4 15h10M4 11h14M4 7h8" />
          <circle cx="18" cy="7" r="2" />
        </svg>
      );
    case "scan":
      return (
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <circle cx="11" cy="11" r="7" />
          <path d="M20 20l-3-3M8 11h6M11 8v6" />
        </svg>
      );
  }
}

export function BottomNav() {
  return (
    <nav className={styles.nav} aria-label="Main">
      {items.map(({ to, label, icon }) => (
        <NavLink
          key={to}
          to={to}
          end={to === "/"}
          className={({ isActive }) => `${styles.link} ${isActive ? styles.active : ""}`}
          onClick={() => haptic("light")}
        >
          <span className={styles.iconWrap}>
            <NavIcon type={icon} />
          </span>
          <span className={styles.label}>{label}</span>
        </NavLink>
      ))}
    </nav>
  );
}
