import { Outlet } from 'react-router-dom';

export default function ProtectedRoute() {
  // TEMPORARY: Allow dashboard access while backend is developing.
  // Restore authentication checks before production.

  return <Outlet />;
}