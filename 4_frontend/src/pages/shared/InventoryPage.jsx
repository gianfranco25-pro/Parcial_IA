import { useState, useEffect } from 'react';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Badge from '../../components/common/Badge';
import Loading from '../../components/common/Loading';
import { useAuth } from '../../hooks/useAuth';
import { useToast } from '../../hooks/useToast';
import inventoryService from '../../services/inventoryService';
import { formatProductType, formatNumber } from '../../utils/formatters';
import IconTotalStock from '../../assets/icons/Total_Stock.svg';
import IconStockBajo from '../../assets/icons/Stock_Bajo.svg';
import IconInventario from '../../assets/icons/Inventario.svg';
import IconHistorial from '../../assets/icons/Historial.svg';
import IconPerfilMujer from '../../assets/icons/Perfil_Mujer.svg';

const InventoryPage = () => {
  const { user, loading: authLoading } = useAuth();
  const [loading, setLoading] = useState(true);
  const [inventory, setInventory] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [showLowStock, setShowLowStock] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [editValues, setEditValues] = useState({});
  const { showSuccess, showError } = useToast();

  useEffect(() => {
    console.log('📦 InventoryPage: authLoading =', authLoading, 'user =', user?.username);
    
    // NO hacer nada si aún está cargando la autenticación
    if (authLoading) {
      console.log('   ⏳ Autenticación aún cargando, esperando...');
      return;
    }
    
    // NO hacer nada si no hay usuario autenticado
    if (!user) {
      console.log('   ❌ No hay usuario autenticado, no cargando inventario');
      setLoading(false);
      return;
    }
    
    console.log('   ✅ Autenticación lista, cargando inventario');
    loadInventory();
  }, [authLoading, user]);

  const loadInventory = async () => {
    try {
      setLoading(true);
      const data = await inventoryService.getAll();
      setInventory(data);
    } catch (error) {
      showError('Error al cargar inventario');
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (item) => {
    setEditingId(item.id);
    setEditValues({
      count_s: item.count_s || 0,
      count_m: item.count_m || 0,
      count_l: item.count_l || 0,
      count_xl: item.count_xl || 0,
      min_stock: item.min_stock || 0,
      unit_price: item.unit_price || 0,
    });
  };

  const handleSave = async (id) => {
    try {
      await inventoryService.update(id, editValues);
      showSuccess('Inventario actualizado');
      setEditingId(null);
      loadInventory();
    } catch (error) {
      showError('Error al actualizar inventario');
    }
  };

  const handleCancel = () => {
    setEditingId(null);
    setEditValues({});
  };

  const filteredInventory = inventory.filter((item) => {
    const matchesSearch = item.display_name
      ?.toLowerCase()
      .includes(searchTerm.toLowerCase());
    const matchesLowStock = !showLowStock || 
      (item.count_total || item.count || 0) < item.min_stock;
    
    return matchesSearch && matchesLowStock;
  });

  // Calcular estadísticas
  const stats = {
    total: inventory.reduce((sum, item) => sum + (item.count_total || item.count || 0), 0),
    lowStock: inventory.filter(item => (item.count_total || item.count || 0) < item.min_stock).length,
    totalValue: inventory.reduce((sum, item) => sum + ((item.count_total || item.count || 0) * (item.unit_price || 0)), 0),
    items: inventory.length
  };

  if (authLoading || loading) {
    return <Loading />;
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      {/* Header con Perfil */}
      <div className="max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-4xl font-bold text-gray-900">Inventario</h1>
            <p className="text-gray-600 text-sm mt-1">Gestiona el stock de prendas y controla el inventario</p>
          </div>
          <div className="flex items-center gap-4">
            <button
              onClick={loadInventory}
              className="flex items-center gap-2 px-4 py-2 bg-purple-100 text-purple-600 font-medium rounded-lg hover:bg-purple-200 transition"
            >
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              Actualizar
            </button>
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

        {/* Tarjetas de Estadísticas */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm hover:shadow-md transition">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm font-medium">Total de Prendas</p>
                <p className="text-3xl font-bold text-gray-900 mt-2">{formatNumber(stats.total)}</p>
              </div>
              <div className="bg-purple-100 rounded-lg p-3">
                <img src={IconTotalStock} alt="Total Stock" className="w-6 h-6" style={{ filter: 'invert(17%) sepia(82%) saturate(1213%) hue-rotate(257deg) brightness(105%) contrast(103%)' }} />
              </div>
            </div>
          </div>

          <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm hover:shadow-md transition">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm font-medium">Stock Bajo</p>
                <p className="text-3xl font-bold text-gray-900 mt-2">{stats.lowStock}</p>
              </div>
              <div className="bg-purple-100 rounded-lg p-3">
                <img src={IconStockBajo} alt="Stock Bajo" className="w-6 h-6" style={{ filter: 'invert(17%) sepia(82%) saturate(1213%) hue-rotate(257deg) brightness(105%) contrast(103%)' }} />
              </div>
            </div>
          </div>

          <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm hover:shadow-md transition">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm font-medium">Tipos de Prendas</p>
                <p className="text-3xl font-bold text-gray-900 mt-2">{stats.items}</p>
              </div>
              <div className="bg-purple-100 rounded-lg p-3">
                <img src={IconInventario} alt="Inventario" className="w-6 h-6" style={{ filter: 'invert(17%) sepia(82%) saturate(1213%) hue-rotate(257deg) brightness(105%) contrast(103%)' }} />
              </div>
            </div>
          </div>

          <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm hover:shadow-md transition">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm font-medium">Valor Total</p>
                <p className="text-3xl font-bold text-gray-900 mt-2">${(stats.totalValue).toFixed(0)}</p>
              </div>
              <div className="bg-purple-100 rounded-lg p-3">
                <img src={IconHistorial} alt="Valor Total" className="w-6 h-6" style={{ filter: 'invert(17%) sepia(82%) saturate(1213%) hue-rotate(257deg) brightness(105%) contrast(103%)' }} />
              </div>
            </div>
          </div>
        </div>

        {/* Filtros */}
        <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm mb-8">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-2">Buscar prenda</label>
              <input
                type="text"
                placeholder="Busca por tipo de prenda..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              />
            </div>
            <div className="flex items-end">
              <label className="flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={showLowStock}
                  onChange={(e) => setShowLowStock(e.target.checked)}
                  className="w-4 h-4 text-purple-600 rounded focus:ring-purple-500 border-gray-300"
                />
                <span className="ml-3 text-sm text-gray-700">Mostrar solo stock bajo</span>
              </label>
            </div>
          </div>
        </div>

        {/* Tabla de Inventario */}
        <div className="bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">Prenda</th>
                  <th className="px-2 py-4 text-center text-xs font-bold text-gray-700 uppercase tracking-wider">S</th>
                  <th className="px-2 py-4 text-center text-xs font-bold text-gray-700 uppercase tracking-wider">M</th>
                  <th className="px-2 py-4 text-center text-xs font-bold text-gray-700 uppercase tracking-wider">L</th>
                  <th className="px-2 py-4 text-center text-xs font-bold text-gray-700 uppercase tracking-wider">XL</th>
                  <th className="px-6 py-4 text-center text-xs font-bold text-gray-700 uppercase tracking-wider">Stock Actual</th>
                  <th className="px-6 py-4 text-center text-xs font-bold text-gray-700 uppercase tracking-wider">Stock Mínimo</th>
                  <th className="px-6 py-4 text-center text-xs font-bold text-gray-700 uppercase tracking-wider">Precio Unitario</th>
                  <th className="px-6 py-4 text-center text-xs font-bold text-gray-700 uppercase tracking-wider">Estado</th>
                  <th className="px-6 py-4 text-right text-xs font-bold text-gray-700 uppercase tracking-wider">Acciones</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {filteredInventory.map((item) => {
                  const currentCount = item.count_total || item.count || 0;
                  const isLowStock = currentCount < item.min_stock;
                  const isEditing = editingId === item.id;

                  return (
                    <tr 
                      key={item.id} 
                      className={`hover:bg-gray-50 transition ${isLowStock ? 'bg-red-50' : ''}`}
                    >
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 bg-purple-600 rounded-lg flex items-center justify-center text-white font-bold">
                            {item.display_name?.[0].toUpperCase()}
                          </div>
                          <div>
                            <div className="text-sm font-semibold text-gray-900">{item.display_name}</div>
                            {isLowStock && (
                              <Badge variant="error" className="mt-1">
                                Stock Bajo
                              </Badge>
                            )}
                          </div>
                        </div>
                      </td>
                      {/* Columnas por talla */}
                      <td className="px-2 py-4 text-center text-sm text-gray-900 font-semibold">{item.count_s ?? 0}</td>
                      <td className="px-2 py-4 text-center text-sm text-gray-900 font-semibold">{item.count_m ?? 0}</td>
                      <td className="px-2 py-4 text-center text-sm text-gray-900 font-semibold">{item.count_l ?? 0}</td>
                      <td className="px-2 py-4 text-center text-sm text-gray-900 font-semibold">{item.count_xl ?? 0}</td>
                      {isEditing ? (
                        <>
                          <td className="px-6 py-4 text-center">
                            <span className="text-sm text-gray-500 italic">
                              {formatNumber(currentCount)}
                              <br />
                              <span className="text-xs">(Editar por tallas)</span>
                            </span>
                          </td>
                          <td className="px-6 py-4 text-center">
                            <input
                              type="number"
                              min="0"
                              value={editValues.min_stock}
                              onChange={(e) =>
                                setEditValues({ ...editValues, min_stock: parseInt(e.target.value) || 0 })
                              }
                              className="w-20 px-3 py-2 border border-gray-300 rounded-lg text-center focus:ring-2 focus:ring-purple-500"
                            />
                          </td>
                          <td className="px-6 py-4 text-center">
                            <input
                              type="number"
                              min="0"
                              step="0.01"
                              value={editValues.unit_price}
                              onChange={(e) =>
                                setEditValues({ ...editValues, unit_price: parseFloat(e.target.value) || 0 })
                              }
                              className="w-24 px-3 py-2 border border-gray-300 rounded-lg text-center focus:ring-2 focus:ring-purple-500"
                            />
                          </td>
                        </>
                      ) : (
                        <>
                          <td className="px-6 py-4 text-center">
                            <span className={`text-sm font-bold ${isLowStock ? 'text-red-600' : 'text-gray-900'}`}>
                              {formatNumber(currentCount)}
                            </span>
                          </td>
                          <td className="px-6 py-4 text-center text-sm text-gray-600">
                            {formatNumber(item.min_stock || 0)}
                          </td>
                          <td className="px-6 py-4 text-center text-sm font-semibold text-gray-900">
                            ${(item.unit_price || 0).toFixed(2)}
                          </td>
                        </>
                      )}
                      <td className="px-6 py-4 text-center">
                        <Badge variant={isLowStock || item.stock_status === 'LOW' ? 'error' : 'success'}>
                          {isLowStock || item.stock_status === 'LOW' ? 'Bajo' : 'Normal'}
                        </Badge>
                      </td>
                      <td className="px-6 py-4 text-right">
                        {isEditing ? (
                          <div className="flex justify-end gap-2">
                            <button
                              onClick={() => handleSave(item.id)}
                              className="px-4 py-2 bg-green-600 text-white text-sm font-medium rounded-lg hover:bg-green-700 transition"
                            >
                              Guardar
                            </button>
                            <button
                              onClick={handleCancel}
                              className="px-4 py-2 bg-gray-300 text-gray-700 text-sm font-medium rounded-lg hover:bg-gray-400 transition"
                            >
                              Cancelar
                            </button>
                          </div>
                        ) : (
                          <button
                            onClick={() => handleEdit(item)}
                            className="px-4 py-2 bg-purple-600 text-white text-sm font-medium rounded-lg hover:bg-purple-700 transition"
                          >
                            Editar
                          </button>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>

            {filteredInventory.length === 0 && (
              <div className="text-center py-16">
                <img src={IconInventario} alt="Sin resultados" className="w-16 h-16 mx-auto mb-4 opacity-50" />
                <p className="text-gray-500 text-lg">No se encontraron resultados</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default InventoryPage;
