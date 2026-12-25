import { useEffect, useState } from 'react';
import { Eye, EyeOff, ShieldCheck } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

export default function Login() {
  const navigate = useNavigate();
  const { login, loading, user } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (user || localStorage.getItem('datavault_token')) navigate('/dashboard', { replace: true });
  }, [user, navigate]);

  const submit = async (event) => {
    event.preventDefault();
    setError('');
    if (!email.trim() || !password) {
      setError('Enter an email address and password.');
      return;
    }
    try {
      await login(email.trim(), password);
      navigate('/dashboard', { replace: true });
    } catch (requestError) {
      setError(requestError.response?.data?.detail || requestError.message || 'Login failed.');
    }
  };

  return (
    <div className="login-page">
      <section className="login-brand">
        <div className="login-brand-mark"><ShieldCheck /></div>
        <h1>DataVault</h1>
        <p>Real-Time Banking Transaction Intelligence Platform</p>
        <div className="tagline">Secure Data. Intelligent Insights. Smarter Banking.</div>
      </section>
      <main className="login-panel">
        <form className="login-card" onSubmit={submit} noValidate>
          <span className="eyebrow">AUTHENTICATION</span>
          <h2>Welcome back</h2>
          <p>Sign in to monitor your banking data operations.</p>
          {error && <div className="form-error" role="alert">{error}</div>}
          <label>Email address
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="name@bank.com" autoComplete="email" />
          </label>
          <label>Password
            <div className="password-field">
              <input type={showPassword ? 'text' : 'password'} value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Enter your password" autoComplete="current-password" />
              <button type="button" onClick={() => setShowPassword((value) => !value)} aria-label={showPassword ? 'Hide password' : 'Show password'}>
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>
          </label>
          <button className="primary-button login-button" type="submit" disabled={loading}>{loading ? 'Signing in...' : 'Sign in'}</button>
        </form>
      </main>
    </div>
  );
}
