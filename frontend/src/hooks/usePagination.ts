import { useState, useCallback } from "react";

/**
 * Manages pagination state (page, pageSize) for TanStack Query lists.
 * Use `keepPreviousData` as the placeholderData option in the query config
 * for smooth page transitions.
 */
export function usePagination(defaultPageSize = 20) {
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(defaultPageSize);

  const resetPage = useCallback(() => setPage(1), []);

  const handleSetPageSize = useCallback((newSize: number) => {
    setPageSize(newSize);
    setPage(1); // reset to first page when changing page size
  }, []);

  return {
    page,
    pageSize,
    setPage,
    setPageSize: handleSetPageSize,
    resetPage,
  };
}
