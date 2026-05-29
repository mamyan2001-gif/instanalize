interface TelegramWebApp {
  ready: () => void;
  expand: () => void;
  initData: string;
  setHeaderColor: (color: string) => void;
  setBackgroundColor: (color: string) => void;
  HapticFeedback?: {
    impactOccurred: (style: string) => void;
    notificationOccurred: (type: string) => void;
  };
}

interface Window {
  Telegram?: { WebApp: TelegramWebApp };
}
