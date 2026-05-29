export function getTelegram() {
  return window.Telegram?.WebApp;
}

export function initTelegramApp() {
  const tg = getTelegram();
  if (!tg) return;
  tg.ready();
  tg.expand();
  tg.setHeaderColor("#ffffff");
  tg.setBackgroundColor("#ffffff");
}

export function getInitData(): string {
  return getTelegram()?.initData || "";
}

export function haptic(type: "light" | "medium" | "heavy" | "success" | "warning" | "error" = "light") {
  const tg = getTelegram();
  if (!tg?.HapticFeedback) return;
  if (type === "success" || type === "warning" || type === "error") {
    tg.HapticFeedback.notificationOccurred(type);
  } else {
    tg.HapticFeedback.impactOccurred(type);
  }
}
