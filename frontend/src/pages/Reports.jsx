import { useState } from 'react';
import { Download, FileBarChart, TriangleAlert } from 'lucide-react';
import { reportService } from '../services/reportService';
import { safeGet } from '../services/serviceHelpers';
import DataTable from '../components/DataTable';
import { downloadCsv } from '../utils/formatters';

const reportTypes = [
  ['daily', 'Daily Transaction Reports'], ['monthly', 'Monthly Transaction Reports'],
  ['customer', 'Customer Transaction History'], ['failures', 'Transaction Failure Reports'],
];

export default function Reports() {
  const [type, setType] = useState('daily'); const [startDate, setStartDate] = useState(''); const [endDate, setEndDate] = useState('');
  const [rows, setRows] = useState([]); const [loading, setLoading] = useState(false); const [error, setError] = useState('');
  const generate = async () => {
    setLoading(true); setError('');
    const params = { start_date: startDate, end_date: endDate };
    const request = type === 'monthly' ? reportService.monthly(params) : type === 'customer'
      ? reportService.customers(params) : type === 'failures' ? reportService.failures(params) : reportService.daily(params);
    const result = await safeGet(() => request);
    setError(result.error || '');
    setRows(result.data?.data || result.data?.reports || result.data || []); setLoading(false);
  };
  const columns = Object.keys(rows[0] || {}).slice(0, 8).map((key) => ({ key, label: key.replaceAll('_', ' ').replace(/\b\w/g, (c) => c.toUpperCase()) }));
  return (
    <div>
      <div className="page-heading"><div><span className="eyebrow">REPORTING CENTER</span><h1>Reports</h1><p>Generate banking, ingestion, and quality reports.</p></div></div>
      <section className="report-types">
        {reportTypes.map(([value, label]) => <button key={value} className={type === value ? 'selected' : ''} onClick={() => setType(value)}><FileBarChart size={18}/>{label}</button>)}
      </section>
      <section className="panel report-filter">
        <label>Start date<input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)}/></label>
        <label>End date<input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)}/></label>
        <button className="primary-button" onClick={generate} disabled={loading}>{loading ? 'Generating...' : 'Generate report'}</button>
        <button className="secondary-button" onClick={() => downloadCsv(`${type}-report.csv`, columns, rows)} disabled={!rows.length}><Download size={16}/>CSV</button>
      </section>
      {error && <div className="inline-error"><TriangleAlert />{error}</div>}
      <section className="panel table-panel"><DataTable columns={columns} rows={rows} loading={loading} rowKey="id" /></section>
    </div>
  );
}
