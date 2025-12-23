import { useState, useEffect } from 'react';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Modal from '../../components/common/Modal';
import Badge from '../../components/common/Badge';
import Loading from '../../components/common/Loading';
import { useToast } from '../../hooks/useToast';
import { useAuth } from '../../hooks/useAuth';
import api from '../../services/api';
import settingsService from '../../services/settingsService';
import { formatRole, formatDate } from '../../utils/formatters';
import IconPerfilMujer from '../../assets/icons/Perfil_Mujer.svg';
import IconClasificacion from '../../assets/icons/Clasificacion.svg';
import IconGestionUsuarios from '../../assets/icons/Gestion_Usuarios.svg';
import IconAgregarUsuario from '../../assets/icons/Agregar_Usuario.svg';
import ImageChicaPoleraRojo from '../../assets/images/chica_polera_rojo.svg';

const UsersPage = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [users, setUsers] = useState([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingUser, setEditingUser] = useState(null);
  const [confidenceThreshold, setConfidenceThreshold] = useState(85);
  const [autoRegister, setAutoRegister] = useState(true);
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    first_name: '',
    last_name: '',
    role: 'seller',
  });
  const { showSuccess, showError } = useToast();

  useEffect(() => {
    loadUsers();
    loadSettings();
  }, []);

  // Guardar configuración cuando cambian los valores (después de inicializar)
  useEffect(() => {
    if (loading) return; // No guardar durante la carga inicial
    
    const timeoutId = setTimeout(() => {
      saveSettings();
    }, 500); // Debounce de 500ms

    return () => clearTimeout(timeoutId);
  }, [confidenceThreshold, autoRegister]);

  const loadSettings = async () => {
    try {
      const data = await settingsService.getSettings();
      setConfidenceThreshold(data.confidence_threshold || 85);
      setAutoRegister(data.auto_register !== undefined ? data.auto_register : true);
    } catch (error) {
      console.error('Error al cargar configuración:', error);
      // Usar valores por defecto si falla
    }
  };

  const saveSettings = async () => {
    try {
      await settingsService.updateSettings({
        confidence_threshold: confidenceThreshold,
        auto_register: autoRegister
      });
      showSuccess('Configuración guardada correctamente');
    } catch (error) {
      showError('Error al guardar configuración');
    }
  };

  const loadUsers = async () => {
    try {
      setLoading(true);
      const response = await api.get('/admin/users');
      setUsers(response.data);
    } catch (error) {
      showError('Error al cargar usuarios');
    } finally {
      setLoading(false);
    }
  };

  const handleOpenModal = (user = null) => {
    if (user) {
      setEditingUser(user);
      setFormData({
        username: user.username,
        email: user.email,
        password: '',
        first_name: user.first_name || '',
        last_name: user.last_name || '',
        role: user.role,
      });
    } else {
      setEditingUser(null);
      setFormData({
        username: '',
        email: '',
        password: '',
        first_name: '',
        last_name: '',
        role: 'seller',
      });
    }
    setIsModalOpen(true);
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setEditingUser(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingUser) {
        const response = await api.put(`/admin/users/${editingUser.id}`, formData);
        if (response.status === 200 || response.status === 204) {
          showSuccess('Usuario actualizado correctamente');
          handleCloseModal();
          await loadUsers();
        }
      } else {
        const response = await api.post('/admin/users', formData);
        if (response.status === 200 || response.status === 201) {
          showSuccess('Usuario creado correctamente');
          handleCloseModal();
          await loadUsers();
        }
      }
    } catch (error) {
      showError(error.response?.data?.message || 'Error al guardar usuario');
    }
  };

  const handleDelete = async (id) => {
    if (!confirm('¿Está seguro de eliminar este usuario?')) return;

    try {
      const response = await api.delete(`/admin/users/${id}`);
      if (response.status === 200 || response.status === 204) {
        showSuccess('Usuario eliminado correctamente');
        await loadUsers();
      }
    } catch (error) {
      showError(error.response?.data?.message || 'Error al eliminar usuario');
    }
  };

  if (loading) {
    return <Loading />;
  }

  return (
    <div>
        {/* Header con Perfil */}
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-4xl font-bold text-gray-900">Configuración</h1>
            <p className="text-gray-600 text-sm mt-1">Ajustes del sistema y preferencias.</p>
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
                <p className="text-xs text-gray-500">Admin</p>
              </div>
              <div className="w-12 h-12 rounded-full overflow-hidden border-2 border-gray-200">
                <img src={IconPerfilMujer} alt="Perfil" className="w-full h-full object-cover" />
              </div>
            </div>
          </div>
        </div>

        {/* Layout con Clasificación e imagen superpuesta */}
        <div className="relative mb-16">
          {/* Card Clasificación */}
          <Card className="p-4 md:p-6 w-full max-w-7xl">
            <div className="flex items-start gap-3 mb-2">
              <div className="w-10 h-10 rounded-lg bg-purple-100 flex items-center justify-center flex-shrink-0">
                <img src={IconClasificacion} alt="Clasificación" className="w-6 h-6" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-gray-900">Clasificación</h2>
                <p className="text-sm text-gray-500 mt-1">Configuración del algoritmo de clasificación automática</p>
              </div>
            </div>

            <div className="space-y-3 mt-3 w-full max-w-5xl">
              {/* Umbral de confianza */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-sm font-medium text-gray-700">Umbral de confianza</label>
                  <span className="text-2xl font-bold text-purple-600">{confidenceThreshold}%</span>
                </div>
                <div className="relative">
                  <input
                    type="range"
                    min="50"
                    max="100"
                    value={confidenceThreshold}
                    onChange={(e) => setConfidenceThreshold(Number(e.target.value))}
                    className="w-full h-2 rounded-lg appearance-none cursor-pointer"
                    style={{
                      background: `linear-gradient(to right, #9333ea ${(confidenceThreshold - 50) * 2}%, #e5e7eb ${(confidenceThreshold - 50) * 2}%)`
                    }}
                  />
                </div>
                <p className="text-xs text-gray-500 mt-1">
                  Prendas con confianza menor a este valor requerirán revisión manual
                </p>
              </div>

              {/* Registro automático */}
              <div className="flex items-center justify-between py-3">
                <div>
                  <h3 className="text-sm font-semibold text-gray-900">Registro automático</h3>
                  <p className="text-sm text-gray-500 mt-1">Registrar automáticamente prendas que superen el umbral</p>
                </div>
                <button
                  onClick={() => setAutoRegister(!autoRegister)}
                  className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-purple-500 focus:ring-offset-2 ${
                    autoRegister ? 'bg-purple-600' : 'bg-gray-200'
                  }`}
                >
                  <span
                    className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                      autoRegister ? 'translate-x-6' : 'translate-x-1'
                    }`}
                  />
                </button>
              </div>
            </div>
          </Card>

          {/* Imagen decorativa superpuesta */}
          <div className="hidden xl:block absolute -top-8 right-0 transform translate-x-[2%] w-56 2xl:w-72">
            <img 
              src={ImageChicaPoleraRojo} 
              alt="Decoración" 
              className="w-full h-auto"
            />
          </div>
        </div>

        {/* Card Gestión de Usuarios - Ancho completo debajo */}
        <Card className="p-6">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-start gap-3">
              <div className="w-10 h-10 rounded-lg bg-purple-100 flex items-center justify-center flex-shrink-0">
                <img src={IconGestionUsuarios} alt="Gestión Usuarios" className="w-6 h-6" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-gray-900">Gestión de usuarios</h2>
                <p className="text-sm text-gray-500 mt-1">Usuarios con acceso al sistema</p>
              </div>
            </div>
            <button
              onClick={() => handleOpenModal()}
              className="flex items-center gap-2 px-4 py-2 bg-purple-600 text-white font-medium rounded-lg hover:bg-purple-700 transition-colors"
            >
              <img src={IconAgregarUsuario} alt="Agregar" className="w-5 h-5" />
              Agregar usuario
            </button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500">Usuario</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500">Email</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500">Rol</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500">Última actividad</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500">Acciones</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {users.map((userItem) => (
                  <tr key={userItem.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-4 py-4">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-purple-100 flex items-center justify-center">
                          <span className="text-sm font-bold text-purple-600">
                            {userItem.first_name?.charAt(0) || userItem.username?.charAt(0).toUpperCase()}
                            {userItem.last_name?.charAt(0) || ''}
                          </span>
                        </div>
                        <span className="text-sm font-medium text-gray-900">
                          {userItem.first_name && userItem.last_name 
                            ? `${userItem.first_name} ${userItem.last_name}`
                            : userItem.username}
                        </span>
                      </div>
                    </td>
                    <td className="px-4 py-4 text-sm text-gray-600">{userItem.email}</td>
                    <td className="px-4 py-4">
                      <Badge variant={userItem.role === 'admin' ? 'primary' : 'secondary'}>
                        {formatRole(userItem.role)}
                      </Badge>
                    </td>
                    <td className="px-4 py-4 text-sm text-gray-600">
                      {formatDate(userItem.created_at, true)}
                    </td>
                    <td className="px-4 py-4">
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => handleOpenModal(userItem)}
                          className="text-sm text-gray-600 hover:text-gray-900 font-medium"
                        >
                          Editar
                        </button>
                        <button
                          onClick={() => handleDelete(userItem.id)}
                          className="text-red-600 hover:text-red-700"
                        >
                          <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M9 2a1 1 0 00-.894.553L7.382 4H4a1 1 0 000 2v10a2 2 0 002 2h8a2 2 0 002-2V6a1 1 0 100-2h-3.382l-.724-1.447A1 1 0 0011 2H9zM7 8a1 1 0 012 0v6a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v6a1 1 0 102 0V8a1 1 0 00-1-1z" clipRule="evenodd" />
                          </svg>
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>

        {/* Modal Crear/Editar */}
        <Modal isOpen={isModalOpen} onClose={handleCloseModal} title={editingUser ? 'Editar Usuario' : 'Nuevo Usuario'}>
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Usuario"
              value={formData.username}
              onChange={(e) => setFormData({ ...formData, username: e.target.value })}
              required
              disabled={!!editingUser}
            />
            <Input
              label="Email"
              type="email"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              required
            />
            {!editingUser && (
              <Input
                label="Contraseña"
                type="password"
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                required
              />
            )}
            <div className="grid grid-cols-2 gap-4">
              <Input
                label="Nombre"
                value={formData.first_name}
                onChange={(e) => setFormData({ ...formData, first_name: e.target.value })}
              />
              <Input
                label="Apellido"
                value={formData.last_name}
                onChange={(e) => setFormData({ ...formData, last_name: e.target.value })}
              />
            </div>
            <Select
              label="Rol"
              value={formData.role}
              onChange={(e) => setFormData({ ...formData, role: e.target.value })}
              options={[
                { value: 'admin', label: 'Administrador' },
                { value: 'seller', label: 'Vendedor' },
              ]}
            />
            <div className="flex justify-end gap-2 pt-4">
              <Button type="button" variant="ghost" onClick={handleCloseModal}>
                Cancelar
              </Button>
              <Button type="submit" variant="primary">
                {editingUser ? 'Actualizar' : 'Crear'}
              </Button>
            </div>
          </form>
        </Modal>
      </div>
  );
};

export default UsersPage;
