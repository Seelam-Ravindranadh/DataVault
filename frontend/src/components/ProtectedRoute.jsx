import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

export default function ProtectedRoute() {
  const { user } = useAuth();
  return user || localStorage.getItem('datavault_token')
    ? <Outlet />
    : <Navigate to="/login" replace />;
}
