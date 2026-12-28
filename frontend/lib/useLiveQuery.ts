import { useEffect, useRef } from "react";

const POLL_INTERVAL_MS = 15000;

/**
 * Re-runs `fetcher` on an interval and whenever the Mini App's webview comes
 * back to the foreground, since Telegram keeps it alive in the background
 * rather than reloading it — without this, data only ever refreshes if the
 * user fully closes and reopens the app.
 */
export function useLiveQuery(fetcher: () => void, deps: unknown[]) {
  const fetcherRef = useRef(fetcher);
  fetcherRef.current = fetcher;

  useEffect(() => {
    fetcherRef.current();

    const interval = setInterval(() => fetcherRef.current(), POLL_INTERVAL_MS);

    function onVisible() {
      if (document.visibilityState === "visible") fetcherRef.current();
    }
    document.addEventListener("visibilitychange", onVisible);
    window.addEventListener("focus", onVisible);

    return () => {
      clearInterval(interval);
      document.removeEventListener("visibilitychange", onVisible);
      window.removeEventListener("focus", onVisible);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
}
