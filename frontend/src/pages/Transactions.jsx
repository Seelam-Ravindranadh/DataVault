import { useEffect, useState } from 'react';
import { Download, Search, SlidersHorizontal, TriangleAlert } from 'lucide-react';
import DataTable from '../components/DataTable';
import StatusBadge from '../components/StatusBadge';
import { transactionService } from '../services/transactionService';
import { safeGet } from '../services/serviceHelpers';
import { downloadCsv, formatCurrency, formatDate } from '../utils/formatters';

export default function Transactions() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('');

  const load = async () => {
    setLoading(true);
    const result = await safeGet(() => transactionService.list({ search, status }));
    setError(result.error || '');
    setRows(result.data?.data || result.data?.transactions || result.data || []);
    setLoading(false);
  };
  useEffect(() => { load(); }, [status]);

  const filtered = rows.filter((row) => Object.values(row).join(' ').toLowerCase().includes(search.toLowerCase()));
  const columns = [
    { key: 'transaction_id', label: 'Transaction ID' },
    { key: 'customer_id', label: 'Customer ID' },
    { key: 'masked_account_number', label: 'Account' },
    { key: 'transaction_date', label: 'Date', render: (v) => formatDate(v) },
    { key: 'transaction_type', label: 'Type' },
    { key: 'payment_channel', label: 'Channel' },
    { key: 'amount', label: 'Amount', render: (v, row) => formatCurrency(v, row.currency) },
    { key: 'status', label: 'Status', render: (v) => <StatusBadge status={v} /> },
    { key: 'source_system', label: 'Source' },
  ];

  return (
    <div>
      <div className="page-heading"><div><span className="eyebrow">TRANSACTION MANAGEMENT</span><h1>Transactions</h1><p>Search and review processed banking transactions.</p></div>
        <button className="secondary-button" onClick={() => downloadCsv('transactions.csv', columns, filtered)} disabled={!filtered.length}><Download size={16}/>Export CSV</button>
      </div>
      <div className="filter-bar">
        <label className="search-field"><Search size={16}/><input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search transactions..." /></label>
        <label className="select-field"><SlidersHorizontal size={16}/><select value={status} onChange={(e) => setStatus(e.target.value)}><option value="">All statuses</option><option>Successful</option><option>Failed</option><option>Pending</option></select></label>
      </div>
      {error && <div className="inline-error"><TriangleAlert />{error}</div>}
      <section className="panel table-panel"><DataTable columns={columns} rows={filtered} loading={loading} rowKey="transaction_id" /></section>
    </div>
  );
}
