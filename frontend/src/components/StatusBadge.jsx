export default function StatusBadge({ status }) {
  const value = String(status || 'Unknown').toLowerCase();
  const tone = ['success', 'successful', 'completed', 'loaded', 'approved', 'active', 'clear'].includes(value)
    ? 'success'
    : ['failed', 'failure', 'critical', 'blocked', 'rejected'].includes(value)
      ? 'danger'
      : 'warning';
  return <span className={`status-badge ${tone}`}><i />{status || 'Unknown'}</span>;
}
