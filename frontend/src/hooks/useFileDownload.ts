import { useCallback, useState } from "react";
import api from "../lib/axios";

interface UseFileDownloadOptions {
  /** HTTP method (default: GET). */
  method?: "GET" | "POST";
  /** Additional body payload for POST requests. */
  body?: unknown;
}

interface UseFileDownloadReturn {
  download: (url: string, filename: string) => Promise<void>;
  isDownloading: boolean;
  error: string | null;
}

/**
 * Hook to download a file from the backend as a blob and trigger
 * a browser download.
 *
 * Usage:
 * ```ts
 * const { download, isDownloading } = useFileDownload();
 * await download("/reportes/ventas?formato=csv", "ventas.csv");
 * ```
 */
export function useFileDownload(
  options: UseFileDownloadOptions = {}
): UseFileDownloadReturn {
  const { method = "GET", body } = options;
  const [isDownloading, setIsDownloading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const download = useCallback(
    async (url: string, filename: string) => {
      setIsDownloading(true);
      setError(null);

      try {
        const response = await api({
          method,
          url,
          data: body,
          responseType: "blob",
        });

        const blob = new Blob([response.data]);
        const objectUrl = URL.createObjectURL(blob);

        const anchor = document.createElement("a");
        anchor.href = objectUrl;
        anchor.download = filename;
        document.body.appendChild(anchor);
        anchor.click();

        // Cleanup
        document.body.removeChild(anchor);
        URL.revokeObjectURL(objectUrl);
      } catch (err) {
        const message =
          err instanceof Error ? err.message : "Error al descargar el archivo";
        setError(message);
        throw err;
      } finally {
        setIsDownloading(false);
      }
    },
    [method, body]
  );

  return { download, isDownloading, error };
}
