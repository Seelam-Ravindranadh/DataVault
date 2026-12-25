import EmptyState from './EmptyState';

export default function DataTable({ columns, rows, loading, rowKey = 'id', onRowClick }) {
  if (loading) return <div className="table-state">Loading records...</div>;
  if (!rows?.length) return <EmptyState title="No records found" />;
  return (
    <div className="table-wrap">
      <table>
        <thead><tr>{columns.map((column) => <th key={column.key}>{column.label}</th>)}</tr></thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={row[rowKey] || index} onClick={() => onRowClick?.(row)} className={onRowClick ? 'clickable-row' : ''}>
              {columns.map((column) => (
                <td key={column.key}>{column.render ? column.render(row[column.key], row) : String(row[column.key] ?? '—')}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
