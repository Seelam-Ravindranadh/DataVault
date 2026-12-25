import { useEffect, useState } from 'react';
import { Play, RefreshCw, RotateCcw, TriangleAlert } from 'lucide-react';
import DataTable from '../components/DataTable';
import StatusBadge from '../components/StatusBadge';
import { pipelineService } from '../services/pipelineService';
import { safeGet } from '../services/serviceHelpers';
import { formatDate } from '../utils/formatters';

const stages = ['Data Extraction', 'AWS S3 Upload', 'Snowpipe Ingestion', 'Bronze Processing', 'Silver Transformation', 'Gold Processing', 'Data Validation'];

export default function PipelineMonitoring() {
  const [rows, setRows] = useState([]); const [loading, setLoading] = useState(true); const [error, setError] = useState('');
  const load = async () => {
    setLoading(true); const result = await safeGet(() => pipelineService.history()); setError(result.error || '');
    setRows(result.data?.data || result.data?.history || result.data || []); setLoading(false);
  };
  useEffect(() => { load(); }, []);
  const run = async (retry = false) => {
    const result = await safeGet(() => pipelineService.run());
    if (result.error) setError(result.error); else await load();
  };
  const columns = [
    { key: 'execution_id', label: 'Execution ID' }, { key: 'status', label: 'Status', render: (v) => <StatusBadge status={v}/> },
    { key: 'start_time', label: 'Started', render: (v) => formatDate(v) }, { key: 'completion_time', label: 'Completed', render: (v) => formatDate(v) },
    { key: 'duration', label: 'Duration' }, { key: 'records_processed', label: 'Records' }, { key: 'failure_message', label: 'Failure' },
  ];
  return (
    <div>
      <div className="page-heading"><div><span className="eyebrow">SNOWFLAKE PIPELINE</span><h1>Pipeline Monitoring</h1><p>Track execution across data lake and warehouse stages.</p></div>
        <div className="button-row"><button className="secondary-button" onClick={load}><RefreshCw size={16}/>Refresh</button><button className="primary-button" onClick={() => run(false)}><Play size={16}/>Run pipeline</button></div>
      </div>
      <section className="stage-strip">{stages.map((stage, index) => <div className="stage" key={stage}><span>{index + 1}</span><strong>{stage}</strong></div>)}</section>
      {error && <div className="inline-error"><TriangleAlert />{error}</div>}
      <section className="panel table-panel"><DataTable columns={columns} rows={rows} loading={loading} rowKey="execution_id" /></section>
    </div>
  );
}
