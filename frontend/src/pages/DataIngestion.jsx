import { useEffect, useState } from 'react';
import { RefreshCw, Play, TriangleAlert } from 'lucide-react';
import DataTable from '../components/DataTable';
import StatusBadge from '../components/StatusBadge';
import { ingestionService } from '../services/ingestionService';
import { safeGet } from '../services/serviceHelpers';
import { formatDate } from '../utils/formatters';

export default function DataIngestion() {
  const [rows, setRows] = useState([]); const [loading, setLoading] = useState(true); const [error, setError] = useState('');
  const load = async () => {
    setLoading(true);
    const result = await safeGet(() => ingestionService.history());
    setError(result.error || ''); setRows(result.data?.data || result.data?.history || result.data || []); setLoading(false);
  };
  useEffect(() => { load(); }, []);
  const start = async () => {
    const result = await safeGet(() => ingestionService.start());
    if (result.error) setError(result.error); else await load();
  };
  const columns = [
    { key: 'source_system', label: 'Source System' }, { key: 'file_name', label: 'File Name' }, { key: 'file_format', label: 'Format' },
    { key: 'file_size', label: 'File Size' }, { key: 'records_received', label: 'Received' }, { key: 'records_loaded', label: 'Loaded' },
    { key: 'records_failed', label: 'Failed' }, { key: 'start_time', label: 'Started', render: (v) => formatDate(v) },
    { key: 'completion_time', label: 'Completed', render: (v) => formatDate(v) },
    { key: 'status', label: 'Status', render: (v) => <StatusBadge status={v} /> },
  ];
  return (
    <div>
      <div className="page-heading"><div><span className="eyebrow">DATA OPERATIONS</span><h1>Data Ingestion</h1><p>Monitor incoming banking data loads.</p></div>
        <div className="button-row"><button className="secondary-button" onClick={load}><RefreshCw size={16}/>Refresh</button><button className="primary-button" onClick={start}><Play size={16}/>Start ingestion</button></div>
      </div>
      {error && <div className="inline-error"><TriangleAlert />{error}</div>}
      <section className="panel table-panel"><DataTable columns={columns} rows={rows} loading={loading} rowKey="id" /></section>
    </div>
  );
}
