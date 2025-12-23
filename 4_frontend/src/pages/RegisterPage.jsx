import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useToast } from '../hooks/useToast';
import authService from '../services/authService';
import Input from '../components/common/Input';
import Button from '../components/common/Button';

const RegisterPage = () => {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
  });
  const [loading, setLoading] = useState(false);
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (formData.password !== formData.confirmPassword) {
      showError('Las contrasenas no coinciden');
      return;
    }

    try {
      setLoading(true);
      await authService.register({
        username: formData.username,
        email: formData.email,
        password: formData.password,
      });
      showSuccess('Usuario registrado exitosamente');
      navigate('/login');
    } catch (error) {
      showError(error.response?.data?.message || 'Error al registrar usuario');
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
                Una cuenta, todo el control de tu operacion
              </h2>
              <p className="mt-4 text-sm text-white/70">
                Activa tu perfil y gestiona inventario, ventas y analisis desde un solo lugar.
              </p>
            </div>
            <div className="mt-10 space-y-3 text-sm text-white/70">
              <div className="flex items-center gap-2">
                <span className="h-1.5 w-1.5 rounded-full bg-white/70" />
                <span>Alta rapida para tu equipo.</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="h-1.5 w-1.5 rounded-full bg-white/70" />
                <span>Roles y permisos configurables.</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="h-1.5 w-1.5 rounded-full bg-white/70" />
                <span>Reportes listos para decision.</span>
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
                <p className="text-xs uppercase tracking-[0.2em] text-gray-500">Registro</p>
                <h1 className="text-2xl font-semibold text-gray-900">Crear cuenta</h1>
              </div>
            </div>
            <p className="mt-3 text-sm text-gray-600">
              Completa tus datos para empezar.
            </p>

            <form onSubmit={handleSubmit} className="mt-8 space-y-4">
              <Input
                label="Usuario"
                name="username"
                value={formData.username}
                onChange={handleChange}
                placeholder="Ingresa tu usuario"
                required
              />

              <Input
                label="Email"
                type="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                placeholder="tu@email.com"
                required
              />

              <Input
                label="Contrasena"
                type="password"
                name="password"
                value={formData.password}
                onChange={handleChange}
                placeholder="Minimo 6 caracteres"
                required
              />

              <Input
                label="Confirmar contrasena"
                type="password"
                name="confirmPassword"
                value={formData.confirmPassword}
                onChange={handleChange}
                placeholder="Repite tu contrasena"
                required
              />

              <Button
                type="submit"
                variant="primary"
                className="w-full"
                loading={loading}
              >
                Registrarse
              </Button>
            </form>

            <div className="mt-6 text-sm text-gray-600">
              Ya tienes cuenta?{' '}
              <Link to="/login" className="font-semibold text-gray-900 hover:text-primary-700 transition-colors">
                Inicia sesion
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RegisterPage;
