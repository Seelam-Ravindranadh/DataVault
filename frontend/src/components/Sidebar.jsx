import { NavLink } from 'react-router-dom';
import {
  Activity, BarChart3, Database, Gauge, GitBranch, LayoutDashboard,
  Settings, ShieldAlert, Users, FileText, X,
} from 'lucide-react';

const items = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/transactions', label: 'Transactions', icon: Activity },
  { to: '/customers', label: 'Customers', icon: Users },
  { to: '/ingestion', label: 'Data Ingestion', icon: Database },
  { to: '/pipelines', label: 'Pipeline Monitoring', icon: GitBranch },
  { to: '/quality', label: 'Data Quality', icon: Gauge },
  { to: '/fraud', label: 'Fraud Monitoring', icon: ShieldAlert },
  { to: '/reports', label: 'Reports', icon: FileText },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export default function Sidebar({ open, onClose }) {
  return (
    <>
      {open && <button className="sidebar-backdrop" aria-label="Close menu" onClick={onClose} />}
      <aside className={`sidebar ${open ? 'sidebar-open' : ''}`}>
        <div className="brand-row">
          <div className="brand-mark"><BarChart3 size={20} /></div>
          <div>
            <strong>DataVault</strong>
            <span>Transaction Intelligence</span>
          </div>
          <button className="icon-button sidebar-close" onClick={onClose} aria-label="Close sidebar"><X /></button>
        </div>
        <nav className="nav-list" aria-label="Primary navigation">
          {items.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} onClick={onClose} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              <Icon size={18} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          <span className="status-dot" />
          <div><strong>Systems operational</strong><small>Last sync just now</small></div>
        </div>
      </aside>
    </>
  );
}
