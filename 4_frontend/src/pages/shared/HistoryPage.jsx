import { useState, useEffect } from 'react';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Badge from '../../components/common/Badge';
import Loading from '../../components/common/Loading';
import { useToast } from '../../hooks/useToast';
import { useAuth } from '../../hooks/useAuth';
import analysisService from '../../services/analysisService';
import { formatDate, formatProductType, formatConfidence } from '../../utils/formatters';
import Historial from '../../assets/icons/Historial.svg';
import IconPerfilMujer from '../../assets/icons/Perfil_Mujer.svg';

const HistoryPage = () => {
  const { user, loading: authLoading } = useAuth();
  const [loading, setLoading] = useState(true);
  const [history, setHistory] = useState([]);
  const [searchId, setSearchId] = useState('');
  const [minConfidence, setMinConfidence] = useState(0);
  const [filters, setFilters] = useState({
    type: '',
    status: '',
    startDate: '',
    endDate: '',
  });
  const { showError } = useToast();

  const clothingTypes = [
    { value: '', label: 'Todos los tipos' },
    { value: 'buzo_mujer_jogger', label: 'Buzo Mujer Jogger' },
    { value: 'buzo_mujer_palazzo', label: 'Buzo Mujer Palazzo' },
    { value: 'buzo_varon', label: 'Buzo Varón' },
    { value: 'polera_unisex', label: 'Polera Unisex' },
  ];

  const statusOptions = [
    { value: '', label: 'Todos los estados' },
    { value: 'confirmed', label: 'Confirmado' },
    { value: 'pending', label: 'Pendiente' },
  ];

  useEffect(() => {
    console.log('📜 HistoryPage: authLoading =', authLoading, 'user =', user?.username);
    
    if (authLoading) {
      console.log('   ⏳ Autenticación aún cargando, esperando...');
      return;
    }
    
    if (!user) {
      console.log('   ❌ No hay usuario autenticado, no cargando historial');
      setLoading(false);
      return;
    }
    
    console.log('   ✅ Autenticación lista, cargando historial');
    loadHistory();
  }, [authLoading, user]);

  const loadHistory = async () => {
    try {
      setLoading(true);
      const data = await analysisService.getHistory(filters);
      setHistory(data);
    } catch (error) {
      showError('Error al cargar historial');
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (field, value) => {
    setFilters({ ...filters, [field]: value });
  };

  const applyFilters = () => {
    loadHistory();
  };

  const clearFilters = () => {
    setFilters({ type: '', status: '', startDate: '', endDate: '' });
    setSearchId('');
    setMinConfidence(0);
    setTimeout(loadHistory, 100);
  };

  // Filter history based on search and filters
  const filteredHistory = history.filter((item) => {
    const matchesId = !searchId || item.id.toString().includes(searchId);
    const matchesType = !filters.type || item.predicted_class === filters.type;
    // Estado: confirmado si final_class existe, pendiente si no
    const itemStatus = item.final_class ? 'confirmed' : 'pending';
    const matchesStatus = !filters.status || itemStatus === filters.status;
    const matchesConfidence = item.confidence >= minConfidence / 100;
    return matchesId && matchesType && matchesStatus && matchesConfidence;
  });

  // Calculate statistics
  const stats = {
    total: history.length,
    confirmed: history.filter((item) => item.final_class).length,
    avgConfidence: history.length > 0 
      ? (history.reduce((sum, item) => sum + item.confidence, 0) / history.length * 100).toFixed(1)
      : 0,
    highConfidence: history.filter((item) => item.confidence >= 0.9).length,
  };

  if (loading) {
    return <Loading />;
  }

  return (
    <div className="space-y-6">
      {/* Header con Perfil */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold text-gray-900">Historial de Análisis</h1>
          <p className="text-gray-600 text-sm mt-1">Revisa todos los análisis realizados y sus clasificaciones</p>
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

      {/* Filtros */}
      <Card className="p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Filtrar Resultados</h3>
        <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
          <Input
            type="text"
            placeholder="Buscar ID..."
            value={searchId}
            onChange={(e) => setSearchId(e.target.value)}
            label="ID de Análisis"
          />
          <Select
            value={filters.type}
            onChange={(e) => handleFilterChange('type', e.target.value)}
            options={clothingTypes}
            label="Tipo de Prenda"
          />
          <Select
            value={filters.status}
            onChange={(e) => handleFilterChange('status', e.target.value)}
            options={statusOptions}
            label="Estado"
          />
          <div className="flex flex-col">
            <label className="text-sm font-medium text-gray-700 mb-2">Confianza Mín.</label>
            <input
              type="range"
              min="0"
              max="100"
              value={minConfidence}
              onChange={(e) => setMinConfidence(Number(e.target.value))}
              className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
            />
            <span className="text-xs text-gray-500 mt-1">{minConfidence}%</span>
          </div>
          <div className="flex items-center justify-end gap-2">
            <Button variant="primary" onClick={applyFilters}>
              Filtrar
            </Button>
            <Button variant="ghost" onClick={clearFilters}>
              Limpiar
            </Button>
          </div>
        </div>
      </Card>

      {/* Resultados */}
      <Card className="p-6">
        <div className="mb-4">
          <h3 className="text-lg font-semibold text-gray-900">
            Resultados <span className="text-purple-600">({filteredHistory.length})</span>
          </h3>
        </div>

        {filteredHistory.length === 0 ? (
          <div className="text-center py-12">
            <svg
              className="w-12 h-12 mx-auto text-gray-400"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
              />
            </svg>
            <p className="mt-2 text-gray-500">No hay análisis que coincidan con los filtros</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 uppercase">Imagen</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 uppercase">ID</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 uppercase">Fecha</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 uppercase">Tipo Predicho</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 uppercase">Confianza</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 uppercase">Tipo Final</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-700 uppercase">Usuario</th>
                </tr>
              </thead>
              <tbody>
                {filteredHistory.map((item) => (
                  <tr key={item.id} className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
                    <td className="px-4 py-3">
                      {item.image_path && (
                        <img
                          src={`/api/uploads/${item.image_path}`}
                          alt="Análisis"
                          className="w-10 h-10 object-cover rounded"
                        />
                      )}
                    </td>
                    <td className="px-4 py-3 text-sm font-medium text-gray-900">{item.id}</td>
                    <td className="px-4 py-3 text-sm text-gray-600">{formatDate(item.created_at, true)}</td>
                    <td className="px-4 py-3 text-sm text-gray-900 font-medium">
                      {formatProductType(item.predicted_class)}
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <div className="w-16 bg-gray-200 rounded-full h-2">
                          <div
                            className={`h-2 rounded-full ${
                              item.confidence >= 0.9
                                ? 'bg-green-500'
                                : item.confidence >= 0.7
                                ? 'bg-yellow-500'
                                : 'bg-red-500'
                            }`}
                            style={{ width: `${item.confidence * 100}%` }}
                          />
                        </div>
                        <span className="text-xs font-semibold text-gray-900 w-10">
                          {formatConfidence(item.confidence)}
                        </span>
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      {item.final_class ? (
                        <Badge variant="success">
                          {formatProductType(item.final_class)}
                        </Badge>
                      ) : (
                        <Badge variant="warning">Pendiente</Badge>
                      )}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-600">{item.username || 'N/A'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
};

export default HistoryPage;
