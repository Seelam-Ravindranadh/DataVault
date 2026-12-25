import { useEffect, useState } from 'react';
import { TriangleAlert } from 'lucide-react';
import DataTable from '../components/DataTable';
import StatusBadge from '../components/StatusBadge';
import { dataQualityService } from '../services/dataQualityService';
import { safeGet } from '../services/serviceHelpers';

export default function DataQuality() {
  const [summary, setSummary] = useState(null); const [issues, setIssues] = useState([]); const [loading, setLoading] = useState(true); const [error, setError] = useState('');
  useEffect(() => {
    Promise.all([safeGet(() => dataQualityService.summary()), safeGet(() => dataQualityService.issues())]).then(([summaryResult, issueResult]) => {
      setSummary(summaryResult.data?.data || summaryResult.data); setIssues(issueResult.data?.data || issueResult.data?.issues || issueResult.data || []);
      setError([summaryResult.error, issueResult.error].filter(Boolean).join(' ')); setLoading(false);
    });
  }, []);
  const cards = [
    ['Duplicate Records', summary?.duplicate_records], ['Null Values', summary?.null_values], ['Invalid Transactions', summary?.invalid_transactions],
    ['Missing Customer Records', summary?.missing_customer_records], ['Reconciliation', summary?.reconciliation_status],
  ];
  const columns = [
    { key: 'issue_type', label: 'Issue' }, { key: 'table_name', label: 'Table' }, { key: 'record_count', label: 'Records' },
    { key: 'severity', label: 'Severity' }, { key: 'status', label: 'Status', render: (v) => <StatusBadge status={v}/> },
  ];
  if (loading) return <div className="loading-state"><span className="spinner" />Loading data quality results...</div>;
  return (
    <div>
      <div className="page-heading"><div><span className="eyebrow">VALIDATION CONTROL</span><h1>Data Quality</h1><p>Review reconciliation and source-to-target validation issues.</p></div></div>
      {error && <div className="inline-error"><TriangleAlert />{error}</div>}
      <section className="metric-grid five">{cards.map(([label, value]) => <article className="metric-card" key={label}><span>{label}</span><strong>{value ?? '—'}</strong></article>)}</section>
      <section className="panel table-panel"><DataTable columns={columns} rows={issues} rowKey="id" /></section>
    </div>
  );
}
