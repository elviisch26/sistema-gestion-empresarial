import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../../contexts/AuthContext";

interface AuthGuardProps {
  /** Override the fallback redirect path (default: /login). */
  redirectTo?: string;
}

/**
 * Route-level guard that redirects unauthenticated users to /login.
 * Also shows a full-page spinner while auth state is being resolved
 * to avoid flashing the login page on refresh.
 */
export default function AuthGuard({ redirectTo = "/login" }: AuthGuardProps) {
  const { isAuthenticated, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary-500 border-t-transparent" />
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to={redirectTo} state={{ from: location }} replace />;
  }

  return <Outlet />;
}
