import { initTelegramApp } from "./telegram";

const MIN_SPLASH_MS = 750;

/** Resolves after Telegram init and a minimum splash duration. */
export function waitForAppBoot(): Promise<void> {
  const started = performance.now();

  initTelegramApp();

  const minDelay = new Promise<void>((resolve) => {
    const elapsed = performance.now() - started;
    const remaining = Math.max(0, MIN_SPLASH_MS - elapsed);
    window.setTimeout(resolve, remaining);
  });

  const nextFrame = new Promise<void>((resolve) => {
    requestAnimationFrame(() => requestAnimationFrame(() => resolve()));
  });

  const fonts = document.fonts?.ready ?? Promise.resolve();

  return Promise.all([minDelay, nextFrame, fonts]).then(() => undefined);
}
