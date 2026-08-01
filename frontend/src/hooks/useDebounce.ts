import { useEffect, useState } from "react";

/**
 * Debounce a value by `delay` milliseconds.
 * Returns the debounced value that updates only after the delay
 * since the last change.
 */
export function useDebounce<T>(value: T, delay = 300): T {
  const [debounced, setDebounced] = useState(value);

  useEffect(() => {
    const timer = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);

  return debounced;
}
