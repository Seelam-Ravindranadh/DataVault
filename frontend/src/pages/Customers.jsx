import { useEffect, useState } from 'react';
import { Search, TriangleAlert } from 'lucide-react';
import DataTable from '../components/DataTable';
import StatusBadge from '../components/StatusBadge';
import { customerService } from '../services/customerService';
import { safeGet } from '../services/serviceHelpers';
import { formatCurrency } from '../utils/formatters';

export default function Customers() {
  const [rows, setRows] = useState([]); const [loading, setLoading] = useState(true); const [error, setError] = useState(''); const [search, setSearch] = useState('');
  useEffect(() => {
    let active = true;
    safeGet(() => customerService.list({ search })).then((result) => {
      if (!active) return;
      setError(result.error || '');
      setRows(result.data?.data || result.data?.customers || result.data || []);
      setLoading(false);
    });
    return () => { active = false; };
  }, [search]);
  const columns = [
    { key: 'customer_id', label: 'Customer ID' }, { key: 'customer_name', label: 'Customer Name' },
    { key: 'masked_account_number', label: 'Account' }, { key: 'account_type', label: 'Account Type' },
    { key: 'total_transactions', label: 'Transactions' },
    { key: 'total_transaction_amount', label: 'Total Amount', render: (v) => formatCurrency(v) },
    { key: 'account_status', label: 'Status', render: (v) => <StatusBadge status={v} /> },
  ];
  return (
    <div>
      <div className="page-heading"><div><span className="eyebrow">CUSTOMER MANAGEMENT</span><h1>Customers</h1><p>Review customer accounts and transaction totals.</p></div></div>
      <div className="filter-bar"><label className="search-field"><Search size={16}/><input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search customers..." /></label></div>
      {error && <div className="inline-error"><TriangleAlert />{error}</div>}
      <section className="panel table-panel"><DataTable columns={columns} rows={rows} loading={loading} rowKey="customer_id" /></section>
    </div>
  );
}
