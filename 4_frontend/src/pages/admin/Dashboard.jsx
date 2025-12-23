import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Badge from '../../components/common/Badge';
import Loading from '../../components/common/Loading';
import { useAuth } from '../../hooks/useAuth';
import analysisService from '../../services/analysisService';
import inventoryService from '../../services/inventoryService';
import salesService from '../../services/salesService';
import { formatNumber, formatCurrency, formatDate } from '../../utils/formatters';
import IconTotalStock from '../../assets/icons/Total_Stock.svg';
import IconTotalMovimiento from '../../assets/icons/Total_Movimiento.svg';
import IconAutomatico from '../../assets/icons/Automatico.svg';
import IconRegistrosHoy from '../../assets/icons/Registros_Hoy.svg';
import IconAlerta from '../../assets/icons/Alerta.svg';
import IconPerfilMujer from '../../assets/icons/Perfil_Mujer.svg';
import ImageChicaPoleraMarron from '../../assets/images/chica_polera_marron.svg';

const Dashboard = () => {
  const { user, loading: authLoading } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  
  // Detectar rol del usuario
  const isAdmin = user?.role === 'admin';
  const isSeller = user?.role === 'seller';
  const [stats, setStats] = useState({
    totalStock: 0,
    totalMovimiento: 0,
    percentAutomatico: 0,
    registrosHoy: 0,
    pendingReview: 0,
  });
  const [weeklyData, setWeeklyData] = useState([
    { day: 'Lun', automatico: 0, revision: 0 },
    { day: 'Mar', automatico: 0, revision: 0 },
    { day: 'Mié', automatico: 0, revision: 0 },
    { day: 'Jue', automatico: 0, revision: 0 },
    { day: 'Vie', automatico: 0, revision: 0 },
    { day: 'Sáb', automatico: 0, revision: 0 },
    { day: 'Dom', automatico: 0, revision: 0 },
  ]);
  const [alerts, setAlerts] = useState([]);

  useEffect(() => {
    console.log('📊 Dashboard: authLoading =', authLoading, 'user =', user?.username);
    
    if (authLoading) return;
    
    if (!user) {
      console.log('   ❌ No hay usuario autenticado');
      setLoading(false);
      return;
    }
    
    console.log('   ✅ Usuario autenticado, cargando dashboard');
    loadDashboardData();
  }, [authLoading, user]);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      console.log('=== INICIANDO CARGA DEL DASHBOARD ===');
      
      // Cargar datos del backend en paralelo
      const [alerts, inventoryStats, analysisStats, allInventory, allAnalysis] = await Promise.all([
        inventoryService.getAlerts().catch(err => { console.error('Error alerts:', err); return []; }),
        inventoryService.getStatistics().catch(err => { console.error('Error inventory stats:', err); return {}; }),
        analysisService.getStatistics(7).catch(err => { console.error('Error analysis stats:', err); return {}; }),
        inventoryService.getAll().catch(err => { console.error('Error inventory:', err); return []; }),
        analysisService.getHistory({ limit: 1000 }).catch(err => { console.error('Error analysis history:', err); return []; })
      ]);

      console.log('📊 Datos recibidos:');
      console.log('  - alerts:', alerts);
      console.log('  - inventoryStats:', inventoryStats);
      console.log('  - analysisStats:', analysisStats);
      console.log('  - allInventory count:', allInventory.length);
      console.log('  - allInventory:', allInventory);
      console.log('  - allAnalysis count:', allAnalysis.length);
      console.log('  - allAnalysis:', allAnalysis);

      // Calcular total de stock (usar count_total del backend)
      const totalStock = allInventory.reduce((sum, item) => sum + (item.count_total || item.count || 0), 0);

      // Calcular registros de hoy
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      const todayRecords = allAnalysis.filter(analysis => {
        const analysisDate = new Date(analysis.created_at);
        analysisDate.setHours(0, 0, 0, 0);
        return analysisDate.getTime() === today.getTime();
      }).length;

      // Calcular porcentaje automático (últimos 7 días)
      const sevenDaysAgo = new Date();
      sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);
      const recentAnalysis = allAnalysis.filter(a => new Date(a.created_at) >= sevenDaysAgo);
      const automaticCount = recentAnalysis.filter(a => a.confidence >= 0.9).length;
      const automaticPercentage = recentAnalysis.length > 0 
        ? Math.round((automaticCount / recentAnalysis.length) * 100) 
        : 0;

      // Total de movimientos (análisis de los últimos 7 días)
      const totalMovimientos = recentAnalysis.length;

      // Calcular datos semanales
      const weeklyData = [];
      const dayNames = ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb'];
      
      for (let i = 6; i >= 0; i--) {
        const date = new Date();
        date.setDate(date.getDate() - i);
        date.setHours(0, 0, 0, 0);
        
        const nextDate = new Date(date);
        nextDate.setDate(nextDate.getDate() + 1);
        
        const dayAnalysis = allAnalysis.filter(a => {
          const analysisDate = new Date(a.created_at);
          return analysisDate >= date && analysisDate < nextDate;
        });
        
        const automatico = dayAnalysis.filter(a => a.confidence >= 0.9).length;
        const revision = dayAnalysis.filter(a => a.confidence < 0.9).length;
        
        weeklyData.push({
          day: dayNames[date.getDay()],
          automatico,
          revision
        });
      }

      // Calcular prendas pendientes de revisión (confidence < 0.9 en últimos 7 días)
      const pendingReview = recentAnalysis.filter(a => a.confidence < 0.9).length;

      console.log('📈 Datos calculados:', { 
        totalStock, 
        todayRecords, 
        automaticPercentage, 
        totalMovimientos,
        weeklyData,
        pendingReview
      });

      setStats({
        totalStock,
        totalMovimiento: totalMovimientos,
        percentAutomatico: automaticPercentage,
        registrosHoy: todayRecords,
        pendingReview
      });
      
      setWeeklyData(weeklyData);
      setAlerts(alerts || []);
      
      console.log('=== FIN CARGA DEL DASHBOARD ===');
    } catch (error) {
      console.error('❌ Error loading dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <Loading />;
  }

  const maxWeeklyTotal = Math.max(
    1,
    ...weeklyData.map((entry) => entry.automatico + entry.revision)
  );

  return (
    <div className="space-y-6 pb-8">
      {/* Header con Perfil */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 text-sm mt-1">
            {isAdmin ? 'Resumen general del inventario y actividad.' : 'Bienvenido a tu panel de ventas'}
          </p>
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
              <p className="text-xs text-gray-500">{isAdmin ? 'Admin' : 'Vendedor'}</p>
            </div>
            <div className="w-12 h-12 rounded-full overflow-hidden border-2 border-gray-200">
              <img src={IconPerfilMujer} alt="Perfil" className="w-full h-full object-cover" />
            </div>
          </div>
        </div>
      </div>

      {/* KPI Cards Grid - 4 Columnas */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        {/* Total Stock */}
        <div className="bg-white rounded-2xl p-5 border border-gray-200 hover:shadow-lg transition-shadow">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <p className="text-gray-600 text-sm font-medium mb-3">Total Stock</p>
              <p className="text-4xl font-bold text-gray-900">{formatNumber(stats.totalStock)}</p>
            </div>
            <div className="w-12 h-12 rounded-xl bg-purple-100 flex items-center justify-center p-2">
              <img src={IconTotalStock} alt="Total Stock" className="w-full h-full object-contain" />
            </div>
          </div>
        </div>

        {/* Total Movimiento */}
        <div className="bg-white rounded-2xl p-5 border border-gray-200 hover:shadow-lg transition-shadow">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <p className="text-gray-600 text-sm font-medium mb-3">Total Movimiento</p>
              <p className="text-4xl font-bold text-gray-900">{formatNumber(stats.totalMovimiento)}</p>
            </div>
            <div className="w-12 h-12 rounded-xl bg-purple-100 flex items-center justify-center p-2">
              <img src={IconTotalMovimiento} alt="Total Movimiento" className="w-full h-full object-contain" />
            </div>
          </div>
        </div>

        {/* % Automático - Solo Admin */}
        {isAdmin && (
          <div className="bg-white rounded-2xl p-5 border border-gray-200 hover:shadow-lg transition-shadow">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <p className="text-gray-600 text-sm font-medium mb-3">Automático</p>
                <p className="text-4xl font-bold text-gray-900">{stats.percentAutomatico}%</p>
              </div>
              <div className="w-12 h-12 rounded-xl bg-purple-100 flex items-center justify-center p-2">
                <img src={IconAutomatico} alt="Automático" className="w-full h-full object-contain" />
              </div>
            </div>
          </div>
        )}

        {/* Registros Hoy - Solo Admin */}
        {isAdmin && (
          <div className="bg-white rounded-2xl p-5 border border-gray-200 hover:shadow-lg transition-shadow">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <p className="text-gray-600 text-sm font-medium mb-3">Registros Hoy</p>
                <p className="text-4xl font-bold text-gray-900">{stats.registrosHoy}</p>
              </div>
              <div className="w-12 h-12 rounded-xl bg-purple-100 flex items-center justify-center p-2">
                <img src={IconRegistrosHoy} alt="Registros Hoy" className="w-full h-full object-contain" />
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Gráfico y Alertas */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Gráfico de Registros - Solo Admin */}
        {isAdmin && (
          <div className="lg:col-span-2">
            <div className="bg-white rounded-2xl p-6 border border-gray-200">
              <h2 className="text-xl font-bold text-gray-900 mb-6">Registros últimos 7 días</h2>
            
            <div className="flex items-end justify-between gap-4 h-64 px-4">
              {weeklyData.map((data, index) => {
                const total = data.automatico + data.revision;
                const heightPercent = total > 0
                  ? Math.min(100, Math.max(5, (total / maxWeeklyTotal) * 100))
                  : 0;
                const automaticHeight = total > 0 ? (data.automatico / total) * 100 : 0;
                
                return (
                  <div key={index} className="flex-1 flex flex-col items-center gap-3">
                    {/* Contenedor de barras apiladas */}
                    <div className="w-full relative flex items-end justify-center" style={{ height: '220px' }}>
                      <div 
                        className="w-full max-w-[48px] flex flex-col rounded-lg overflow-hidden" 
                        style={{ height: `${Math.max(heightPercent, 5)}%` }}
                      >
                        {/* Barra de automático - Púrpura */}
                        <div 
                          className="w-full bg-purple-600 relative"
                          style={{ height: `${automaticHeight}%` }}
                          title={`Automático: ${data.automatico}`}
                        >
                        </div>
                        {/* Barra de revisión - Gris claro */}
                        <div 
                          className="w-full bg-purple-200 relative"
                          style={{ height: `${100 - automaticHeight}%` }}
                          title={`Revisión: ${data.revision}`}
                        >
                        </div>
                      </div>
                    </div>
                    {/* Etiqueta del día */}
                    <span className="text-sm font-medium text-gray-700">{data.day}</span>
                    {/* Valor total */}
                    <span className="text-sm font-bold text-gray-900">{total}</span>
                  </div>
                );
              })}
            </div>

            {/* Leyenda */}
            <div className="flex gap-6 mt-6 pt-4 border-t border-gray-200">
              <div key="legend-automatico" className="flex items-center gap-2">
                <div className="w-4 h-4 rounded bg-purple-600"></div>
                <span className="text-sm font-medium text-gray-700">Automático</span>
              </div>
              <div key="legend-revision" className="flex items-center gap-2">
                <div className="w-4 h-4 rounded bg-purple-200"></div>
                <span className="text-sm font-medium text-gray-700">Revisión</span>
              </div>
            </div>
          </div>
        </div>
        )}

        {/* Alertas */}
        <div className={isAdmin ? '' : 'lg:col-span-3'}>
          <div className="bg-white rounded-2xl p-5 border border-gray-200 h-full">
            <div className="flex items-center gap-2 mb-4">
              <div className="w-8 h-8 flex items-center justify-center">
                <img src={IconAlerta} alt="Alerta" className="w-full h-full object-contain" />
              </div>
              <h2 className="text-xl font-bold text-gray-900">Alertas</h2>
            </div>
            
            <div className="space-y-3">
              {/* Alertas de inventario bajo */}
              {alerts.slice(0, 2).map((alert) => {
                const displayName = alert.item?.display_name || alert.item?.class_name?.replace(/_/g, ' ') || 'Producto';
                const currentTime = new Date().toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' });
                
                return (
                  <div key={alert.item?.id || Math.random()} className="bg-orange-50 rounded-lg p-3 border border-orange-100">
                    <p className="text-sm font-medium text-gray-800">
                      Stock bajo en {displayName}
                    </p>
                    <p className="text-xs text-gray-500 mt-1">{currentTime}</p>
                  </div>
                );
              })}

              {/* Alerta de prendas pendientes de revisión */}
              {stats.pendingReview > 0 && (
                <div className="bg-blue-50 rounded-lg p-3 border border-blue-100">
                  <p className="text-sm font-medium text-gray-800">
                    {stats.pendingReview} prendas pendientes de revisión
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    {new Date().toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' })}
                  </p>
                </div>
              )}

              {/* Sin alertas */}
              {alerts.length === 0 && stats.pendingReview === 0 && (
                <div className="bg-green-50 rounded-lg p-3 border border-green-100">
                  <p className="text-sm font-medium text-gray-800">Sin alertas</p>
                  <p className="text-xs text-gray-500 mt-1">Todo en orden</p>
                </div>
              )}
            </div>

            {/* Imagen de chica con polera marrón */}
            <div className="mt-6 rounded-xl overflow-hidden">
              <img src={ImageChicaPoleraMarron} alt="Chica Polera Marrón" className="w-full h-auto object-cover" />
            </div>
          </div>
        </div>
      </div>

    </div>
  );
};

export default Dashboard;
