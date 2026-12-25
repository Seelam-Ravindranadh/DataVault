import { useEffect, useState } from 'react';
import { Activity, BarChart3, CheckCircle2, CircleDollarSign, Clock3, TriangleAlert, XCircle } from 'lucide-react';
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Pie, PieChart, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { dashboardService } from '../services/dashboardService';
import { safeGet } from '../services/serviceHelpers';
import { formatCurrency, formatNumber } from '../utils/formatters';

const colors = ['#1d4ed8', '#14b8a6', '#f59e0b', '#ef4444', '#64748b'];

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [trends, setTrends] = useState([]);
  const [channels, setChannels] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    Promise.all([
      safeGet(() => dashboardService.summary()),
      safeGet(() => dashboardService.trends()),
      safeGet(() => dashboardService.channels()),
    ]).then(([summaryResult, trendResult, channelResult]) => {
      if (!active) return;
      if (summaryResult.error || trendResult.error || channelResult.error) {
        setError([summaryResult.error, trendResult.error, channelResult.error].filter(Boolean).join(' '));
      }
      setSummary(summaryResult.data?.data || summaryResult.data);
      setTrends(trendResult.data?.data || trendResult.data?.trends || trendResult.data || []);
      setChannels(channelResult.data?.data || channelResult.data?.channels || channelResult.data || []);
      setLoading(false);
    });
    return () => { active = false; };
  }, []);

  if (loading) return <div className="loading-state"><span className="spinner" />Loading dashboard...</div>;
  if (error && !summary) return <div className="error-state"><TriangleAlert />{error}</div>;

  const cards = [
    ['Total Transactions', summary?.total_transactions, Activity, 'blue'],
    ['Successful', summary?.successful_transactions, CheckCircle2, 'green'],
    ['Failed', summary?.failed_transactions, XCircle, 'red'],
    ['Pending', summary?.pending_transactions, Clock3, 'orange'],
    ['Transaction Amount', formatCurrency(summary?.total_transaction_amount), CircleDollarSign, 'blue'],
    ['Average Value', formatCurrency(summary?.average_transaction_value), BarChart3, 'purple'],
  ];

  return (
    <div>
      <div className="page-heading">
        <div><span className="eyebrow">OPERATIONS OVERVIEW</span><h1>Transaction Dashboard</h1><p>Real-time view of banking transaction activity.</p></div>
        <span className="live-pill"><i />Live monitoring</span>
      </div>
      {error && <div className="inline-error"><TriangleAlert />Some dashboard sources returned errors: {error}</div>}
      <section className="metric-grid">
        {cards.map(([label, value, Icon, tone]) => (
          <article className="metric-card" key={label}>
            <div className={`metric-icon ${tone}`}><Icon size={20} /></div>
            <span>{label}</span>
            <strong>{typeof value === 'number' ? formatNumber(value) : value || '—'}</strong>
          </article>
        ))}
      </section>
      <section className="chart-grid">
        <article className="panel chart-wide">
          <div className="panel-heading"><div><span>Transaction Volume</span><strong>Daily activity</strong></div></div>
          {trends.length ? (
            <ResponsiveContainer width="100%" height={260}>
              <AreaChart data={trends} margin={{ top: 10, right: 8, left: -15, bottom: 0 }}>
                <defs><linearGradient id="volume" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#2563eb" stopOpacity={0.28}/><stop offset="95%" stopColor="#2563eb" stopOpacity={0}/></linearGradient></defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e8edf5" />
                <XAxis dataKey="date" tickLine={false} axisLine={false} fontSize={12} />
                <YAxis tickLine={false} axisLine={false} fontSize={12} />
                <Tooltip />
                <Area type="monotone" dataKey="count" stroke="#2563eb" strokeWidth={2} fill="url(#volume)" />
              </AreaChart>
            </ResponsiveContainer>
          ) : <div className="chart-empty">No transaction trend data returned by the backend.</div>}
        </article>
        <article className="panel">
          <div className="panel-heading"><div><span>Payment Channels</span><strong>Distribution</strong></div></div>
          {channels.length ? (
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie data={channels} dataKey="count" nameKey="channel" cx="50%" cy="50%" innerRadius={58} outerRadius={88} paddingAngle={3}>
                  {channels.map((_, index) => <Cell key={index} fill={colors[index % colors.length]} />)}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          ) : <div className="chart-empty">No channel data returned by the backend.</div>}
        </article>
      </section>
    </div>
  );
}
