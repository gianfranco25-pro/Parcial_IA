import { useState, useEffect } from 'react';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Loading from '../../components/common/Loading';
import { useAuth } from '../../hooks/useAuth';
import { useToast } from '../../hooks/useToast';
import authService from '../../services/authService';
import IconPerfilMujer from '../../assets/icons/Perfil_Mujer.svg';

const ProfilePage = () => {
  const { user, setUser } = useAuth();
  const { showSuccess, showError } = useToast();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    email: '',
  });
  const [passwordData, setPasswordData] = useState({
    current_password: '',
    new_password: '',
    confirm_password: '',
  });

  useEffect(() => {
    if (user) {
      setFormData({
        first_name: user.first_name || '',
        last_name: user.last_name || '',
        email: user.email || '',
      });
    }
  }, [user]);

  const handleProfileUpdate = async (e) => {
    e.preventDefault();
    try {
      setLoading(true);
      const updated = await authService.updateProfile(formData);
      setUser(updated);
      showSuccess('Perfil actualizado correctamente');
    } catch (error) {
      showError(error.response?.data?.message || 'Error al actualizar perfil');
    } finally {
      setLoading(false);
    }
  };

  const handlePasswordChange = async (e) => {
    e.preventDefault();
    
    if (passwordData.new_password !== passwordData.confirm_password) {
      showError('Las contraseñas no coinciden');
      return;
    }

    try {
      setLoading(true);
      await authService.changePassword(passwordData);
      showSuccess('Contraseña cambiada correctamente');
      setPasswordData({ current_password: '', new_password: '', confirm_password: '' });
    } catch (error) {
      showError(error.response?.data?.message || 'Error al cambiar contraseña');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
        {/* Header con Perfil */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold text-gray-900">Mi Perfil</h1>
            <p className="text-gray-600 text-sm mt-1">Gestiona tu información personal y seguridad</p>
          </div>
          <div className="flex items-center gap-4">
            <div className="relative group cursor-pointer">
              <div className="w-12 h-12 rounded-full bg-yellow-400 flex items-center justify-center hover:bg-yellow-500 transition-all duration-200">
                <svg className="w-7 h-7 text-white" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M12 22c1.1 0 2-.9 2-2h-4c0 1.1.9 2 2 2zm6-6v-5c0-3.07-1.63-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.64 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2zm-2 1H8v-6c0-2.48 1.51-4.5 4-4.5s4 2.02 4 4.5v6z"/>
                </svg>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="text-right">
                <p className="font-bold text-gray-900">{user?.first_name || user?.username}</p>
                <p className="text-xs text-gray-500">{user?.role === 'admin' ? 'Admin' : 'Vendedor'}</p>
              </div>
              <div className="w-12 h-12 rounded-full overflow-hidden border-2 border-gray-200">
                <img src={IconPerfilMujer} alt="Perfil" className="w-full h-full object-cover" />
              </div>
            </div>
          </div>
        </div>

        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-1">Información Personal</h2>
          <p className="text-gray-600 text-sm">Actualiza tus datos personales</p>
        </div>

        {/* Información del perfil */}
        <Card>
          <form onSubmit={handleProfileUpdate} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input
                label="Nombre"
                value={formData.first_name}
                onChange={(e) => setFormData({ ...formData, first_name: e.target.value })}
                required
              />
              <Input
                label="Apellido"
                value={formData.last_name}
                onChange={(e) => setFormData({ ...formData, last_name: e.target.value })}
                required
              />
            </div>
            <Input
              label="Email"
              type="email"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              required
            />
            <Input
              label="Usuario"
              value={user?.username || ''}
              disabled
            />
            <Button type="submit" variant="primary" loading={loading}>
              Guardar Cambios
            </Button>
          </form>
        </Card>

        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-1">Seguridad</h2>
          <p className="text-gray-600 text-sm">Cambia tu contraseña</p>
        </div>

        {/* Cambiar contraseña */}
        <Card>
          <form onSubmit={handlePasswordChange} className="space-y-4">
            <Input
              label="Contraseña Actual"
              type="password"
              value={passwordData.current_password}
              onChange={(e) => setPasswordData({ ...passwordData, current_password: e.target.value })}
              required
            />
            <Input
              label="Nueva Contraseña"
              type="password"
              value={passwordData.new_password}
              onChange={(e) => setPasswordData({ ...passwordData, new_password: e.target.value })}
              required
            />
            <Input
              label="Confirmar Nueva Contraseña"
              type="password"
              value={passwordData.confirm_password}
              onChange={(e) => setPasswordData({ ...passwordData, confirm_password: e.target.value })}
              required
            />
            <Button type="submit" variant="primary" loading={loading}>
              Cambiar Contraseña
            </Button>
          </form>
        </Card>
      </div>
  );
};

export default ProfilePage;
