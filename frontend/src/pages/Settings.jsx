import { useAuth } from '../hooks/useAuth';

export default function Settings() {
  const { user, logout } = useAuth();
  return (
    <div>
      <div className="page-heading"><div><span className="eyebrow">SYSTEM SETTINGS</span><h1>Settings</h1><p>Current DataVault session and API configuration.</p></div></div>
      <section className="settings-grid">
        <article className="panel settings-card"><span>PROFILE</span><h3>{user?.name || user?.email || 'Operations Administrator'}</h3><p>{user?.role || 'Administrator'}</p><button className="danger-button" onClick={logout}>Sign out</button></article>
        <article className="panel settings-card"><span>API CONNECTION</span><h3>FastAPI backend</h3><p>{import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'}</p></article>
      </section>
    </div>
  );
}
