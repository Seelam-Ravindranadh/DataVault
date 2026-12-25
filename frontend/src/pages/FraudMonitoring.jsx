import { useEffect, useState } from 'react';
import { Search, TriangleAlert } from 'lucide-react';
import DataTable from '../components/DataTable';
import StatusBadge from '../components/StatusBadge';
import { fraudService } from '../services/fraudService';
import { safeGet } from '../services/serviceHelpers';
import { formatCurrency, formatDate } from '../utils/formatters';

export default function FraudMonitoring() {
  const [rows, setRows] = useState([]); const [summary, setSummary] = useState(null); const [loading, setLoading] = useState(true); const [error, setError] = useState('');
  const [risk, setRisk] = useState(''); const [search, setSearch] = useState('');
  const load = async () => {
    setLoading(true);
    const [result, summaryResult] = await Promise.all([
      safeGet(() => fraudService.transactions({ risk_level: risk })),
      safeGet(() => fraudService.summary()),
    ]);
    setRows(result.data?.data || result.data?.transactions || result.data || []);
    setSummary(summaryResult.data?.data || summaryResult.data);
    setError([result.error, summaryResult.error].filter(Boolean).join(' ')); setLoading(false);
  };
  useEffect(() => { load(); }, [risk]);
  const filtered = rows.filter((row) => Object.values(row).join(' ').toLowerCase().includes(search.toLowerCase()));
  const columns = [
    { key: 'transaction_id', label: 'Transaction ID' }, { key: 'customer_id', label: 'Customer ID' },
    { key: 'amount', label: 'Amount', render: (v, row) => formatCurrency(v, row.currency) },
    { key: 'location', label: 'Location' }, { key: 'rule_triggered', label: 'Rule Triggered' },
    { key: 'detection_date', label: 'Detected', render: (v) => formatDate(v) },
    { key: 'risk_level', label: 'Risk', render: (v) => <StatusBadge status={v}/> },
    { key: 'review_status', label: 'Review', render: (v) => <StatusBadge status={v}/> },
  ];
  return (
    <div>
      <div className="page-heading"><div><span className="eyebrow">RULE-BASED MONITORING</span><h1>Fraud Monitoring</h1><p>Review transactions flagged by configurable backend rules.</p></div></div>
      <div className="notice">This interface shows rule-triggered alerts only. It does not provide certified fraud detection or automatic account blocking.</div>
      {summary && <section className="metric-grid five">
        <article className="metric-card"><span>Flagged Transactions</span><strong>{summary.flagged_transactions ?? '—'}</strong></article>
        <article className="metric-card"><span>Critical</span><strong>{summary.critical_count ?? '—'}</strong></article>
        <article className="metric-card"><span>High Risk</span><strong>{summary.high_count ?? '—'}</strong></article>
        <article className="metric-card"><span>Pending Review</span><strong>{summary.pending_review ?? '—'}</strong></article>
      </section>}
      <div className="filter-bar"><label className="search-field"><Search size={16}/><input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search flagged transactions..." /></label>
        <label className="select-field"><select value={risk} onChange={(e) => setRisk(e.target.value)}><option value="">All risk levels</option><option>Critical</option><option>High</option><option>Medium</option><option>Low</option></select></label>
      </div>
      {error && <div className="inline-error"><TriangleAlert />{error}</div>}
      <section className="panel table-panel"><DataTable columns={columns} rows={filtered} loading={loading} rowKey="transaction_id" /></section>
    </div>
  );
}
