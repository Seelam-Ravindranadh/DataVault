export default function EmptyState({ title = 'No data available', detail = 'No records matched the current request.' }) {
  return <div className="empty-state"><strong>{title}</strong><span>{detail}</span></div>;
}
