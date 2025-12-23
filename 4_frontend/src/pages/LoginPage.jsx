import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useToast } from '../hooks/useToast';
import Input from '../components/common/Input';
import Button from '../components/common/Button';

const LoginPage = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const { showError } = useToast();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!username || !password) {
      showError('Por favor ingresa usuario y contrasena');
      return;
    }

    setLoading(true);
    try {
      const user = await login(username, password);
      if (user.role === 'admin') {
        navigate('/admin/dashboard');
      } else {
        navigate('/seller/dashboard');
      }
    } catch (error) {
      showError(error.response?.data?.message || 'Error al iniciar sesion');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#f5f3ee] flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-5xl">
        <div className="grid overflow-hidden rounded-3xl border border-black/10 bg-white shadow-[0_24px_60px_rgba(15,23,42,0.18)] md:grid-cols-2">
          <div className="relative hidden md:flex flex-col justify-between bg-[#0f172a] px-10 py-12 text-white">
            <div>
              <span className="text-xs uppercase tracking-[0.35em] text-white/60">InventarioIA</span>
              <h2 className="mt-4 text-3xl font-semibold leading-tight">
                Control elegante para tu inventario de prendas
              </h2>
              <p className="mt-4 text-sm text-white/70">
                Centraliza usuarios, stock y analisis con una vista limpia y rapida.
              </p>
            </div>
            <div className="mt-10 space-y-3 text-sm text-white/70">
              <div className="flex items-center gap-2">
                <span className="h-1.5 w-1.5 rounded-full bg-white/70" />
                <span>Clasificacion inteligente en segundos.</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="h-1.5 w-1.5 rounded-full bg-white/70" />
                <span>Paneles claros para ventas y stock.</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="h-1.5 w-1.5 rounded-full bg-white/70" />
                <span>Acceso seguro con roles por usuario.</span>
              </div>
            </div>
            <div className="pointer-events-none absolute -left-16 top-10 h-40 w-40 rounded-full border border-white/15" />
            <div className="pointer-events-none absolute bottom-8 right-10 h-24 w-24 rounded-full bg-white/5" />
          </div>

          <div className="px-8 py-10 sm:px-12">
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary-600 text-white shadow-sm">
                <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                </svg>
              </div>
              <div>
                <p className="text-xs uppercase tracking-[0.2em] text-gray-500">Acceso</p>
                <h1 className="text-2xl font-semibold text-gray-900">Inicia sesion</h1>
              </div>
            </div>
            <p className="mt-3 text-sm text-gray-600">
              Ingresa tus credenciales para continuar.
            </p>

            <form onSubmit={handleSubmit} className="mt-8 space-y-5">
              <Input
                label="Usuario"
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="Ingresa tu usuario"
                autoComplete="username"
              />

              <Input
                label="Contrasena"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Ingresa tu contrasena"
                autoComplete="current-password"
              />

              <Button
                type="submit"
                variant="primary"
                className="w-full"
                loading={loading}
                disabled={loading}
              >
                Iniciar sesion
              </Button>
            </form>

            <div className="mt-6 text-sm text-gray-600">
              No tienes una cuenta?{' '}
              <button
                onClick={() => navigate('/register')}
                className="font-semibold text-gray-900 hover:text-primary-700 transition-colors"
              >
                Registrate aqui
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
