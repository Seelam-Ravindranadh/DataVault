import { ChevronDown, Menu, Search } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import NotificationBell from './NotificationBell';

export default function Navbar({ onMenu }) {
  const { user, logout } = useAuth();
  const name = user?.name || user?.email || 'Operations Admin';
  const role = user?.role || 'Administrator';

  return (
    <header className="topbar">
      <button className="icon-button mobile-menu" onClick={onMenu} aria-label="Open menu"><Menu /></button>
      <div className="global-search">
        <Search size={17} />
        <input aria-label="Global search" placeholder="Search transactions, customers, reports..." />
        <kbd>⌘ K</kbd>
      </div>
      <div className="topbar-actions">
        <NotificationBell />
        <div className="profile-divider" />
        <div className="avatar">{name.charAt(0).toUpperCase()}</div>
        <div className="profile-copy">
          <strong>{name}</strong>
          <span>{role}</span>
        </div>
        <button className="icon-button" aria-label="Logout" title="Logout" onClick={logout}><ChevronDown size={16} /></button>
      </div>
    </header>
  );
}
