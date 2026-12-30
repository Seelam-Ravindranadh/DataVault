import { useEffect, useRef, useState } from 'react';
import { Bell, ShieldAlert, XCircle } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { notificationService } from '../services/notificationService';
import { formatDate } from '../utils/formatters';

export default function NotificationBell() {
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState([]);
  const [count, setCount] = useState(0);
  const ref = useRef(null);
  const navigate = useNavigate();

  const loadNotifications = async () => {
    try {
      const res = await notificationService.list();
      const data = res.data || {};
      setItems(data.items || []);
      setCount(data.count || 0);
    } catch {
      // Keep UI quiet if offline
    }
  };

  useEffect(() => {
    loadNotifications();
    const timer = setInterval(loadNotifications, 60000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleItemClick = (item) => {
    setOpen(false);
    navigate(item.type === 'PIPELINE' ? '/pipelines' : '/fraud');
  };

  return (
    <div className="notification-wrapper" ref={ref} style={{ position: 'relative' }}>
      <button
        type="button"
        className="icon-button"
        onClick={() => setOpen((prev) => !prev)}
        aria-label="Notifications"
        style={{ position: 'relative' }}
      >
        <Bell size={18} />
        {count > 0 && (
          <span
            style={{
              position: 'absolute',
              top: '-4px',
              right: '-4px',
              background: '#ef4444',
              color: '#fff',
              fontSize: '10px',
              fontWeight: 700,
              borderRadius: '999px',
              padding: '2px 5px',
              lineHeight: 1,
            }}
          >
            {count > 9 ? '9+' : count}
          </span>
        )}
      </button>

      {open && (
        <div
          style={{
            position: 'absolute',
            right: 0,
            top: '42px',
            width: '340px',
            maxHeight: '400px',
            overflowY: 'auto',
            background: '#FCFAF2',
            border: '1px solid #DCD9C9',
            borderRadius: '12px',
            boxShadow: '0 12px 32px rgba(15, 23, 42, 0.14)',
            zIndex: 1000,
          }}
        >
          <div
            style={{
              padding: '12px 14px',
              borderBottom: '1px solid #EDEBE0',
              fontWeight: 600,
              fontSize: '13px',
              display: 'flex',
              justifyContent: 'space-between',
            }}
          >
            <span>Alerts & Notifications</span>
            <span style={{ color: '#64748b', fontWeight: 500 }}>{count} unread</span>
          </div>

          {items.length === 0 ? (
            <div style={{ padding: '20px', textAlign: 'center', color: '#64748b', fontSize: '13px' }}>
              No critical alerts or pipeline failures.
            </div>
          ) : (
            items.map((item) => (
              <button
                key={`${item.type}-${item.id}`}
                type="button"
                onClick={() => handleItemClick(item)}
                style={{
                  width: '100%',
                  textAlign: 'left',
                  background: 'transparent',
                  border: 'none',
                  borderBottom: '1px solid #EDEBE0',
                  padding: '12px 14px',
                  display: 'flex',
                  gap: '10px',
                  cursor: 'pointer',
                }}
              >
                {item.type === 'PIPELINE' ? (
                  <XCircle size={18} color="#dc2626" style={{ flexShrink: 0, marginTop: '2px' }} />
                ) : (
                  <ShieldAlert size={18} color="#ea580c" style={{ flexShrink: 0, marginTop: '2px' }} />
                )}
                <div style={{ minWidth: 0 }}>
                  <div style={{ fontSize: '13px', fontWeight: 600, color: '#23261B' }}>
                    {item.title}
                  </div>
                  <div style={{ fontSize: '12px', color: '#475569', marginTop: '2px' }}>
                    {item.message}
                  </div>
                  <div style={{ fontSize: '11px', color: '#94a3b8', marginTop: '4px' }}>
                    {formatDate(item.created_at)}
                  </div>
                </div>
              </button>
            ))
          )}
        </div>
      )}
    </div>
  );
}

