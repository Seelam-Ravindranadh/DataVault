import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import api from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('datavault_user')) || null;
    } catch {
      return null;
    }
  });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const expiresAt = Number(localStorage.getItem('datavault_expires_at') || 0);
    if (expiresAt && expiresAt <= Date.now()) logout();
  }, []);

  const login = async (email, password) => {
    setLoading(true);
    try {
      const { data } = await api.post('/auth/login', { email, password });
      const token = data.token || data.access_token;
      if (!token) throw new Error('The authentication response did not include a token.');
      localStorage.setItem('datavault_token', token);
      localStorage.setItem('datavault_user', JSON.stringify(data.user || { email, name: data.name }));
      if (data.expires_in) {
        localStorage.setItem('datavault_expires_at', String(Date.now() + Number(data.expires_in) * 1000));
      }
      setUser(data.user || { email, name: data.name });
      return data;
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    localStorage.removeItem('datavault_token');
    localStorage.removeItem('datavault_user');
    localStorage.removeItem('datavault_expires_at');
    setUser(null);
  };

  const value = useMemo(() => ({ user, loading, login, logout }), [user, loading]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used inside AuthProvider');
  return context;
}
