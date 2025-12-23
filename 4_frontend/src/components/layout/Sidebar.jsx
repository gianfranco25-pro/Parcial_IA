import { NavLink } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth';
import DashboardIcon from '@/assets/icons/Dashboard.svg';
import AnalyzeIcon from '@/assets/icons/Analizar_Prenda.svg';
import InventoryIcon from '@/assets/icons/Inventario.svg';
import HistoryIcon from '@/assets/icons/Historial.svg';
import ConfigIcon from '@/assets/icons/Configuracion.svg';

const adminMenuItems = [
  { path: '/admin/dashboard', label: 'Dashboard', icon: DashboardIcon },
  { path: '/admin/analyze', label: 'Analizar prenda', icon: AnalyzeIcon },
  { path: '/admin/inventory', label: 'Inventario', icon: InventoryIcon },
  { path: '/admin/history', label: 'Historial', icon: HistoryIcon },
  { path: '/admin/users', label: 'Usuarios', icon: ConfigIcon },
];

const sellerMenuItems = [
  { path: '/seller/dashboard', label: 'Dashboard', icon: DashboardIcon },
  { path: '/seller/inventory', label: 'Inventario', icon: InventoryIcon },
  { path: '/seller/sales', label: 'Ventas', icon: HistoryIcon },
];

const Sidebar = () => {
  const { user } = useAuth();
  const menuItems = user?.role === 'admin' ? adminMenuItems : sellerMenuItems;

  return (
    <aside className="w-72 bg-[#F4F4F5] border-r border-gray-200 flex flex-col">
      {/* Navigation */}
      <nav className="flex-1 p-4 space-y-1">
        {menuItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                isActive
                  ? 'bg-purple-50 text-[#7039c5] font-medium'
                  : 'text-gray-600 hover:bg-gray-50'
              }`
            }
          >
            {({ isActive }) => (
              <>
                <div 
                  className="w-5 h-5"
                  style={{
                    WebkitMaskImage: `url(${item.icon})`,
                    maskImage: `url(${item.icon})`,
                    WebkitMaskSize: 'contain',
                    maskSize: 'contain',
                    WebkitMaskRepeat: 'no-repeat',
                    maskRepeat: 'no-repeat',
                    WebkitMaskPosition: 'center',
                    maskPosition: 'center',
                    backgroundColor: isActive ? '#7039c5' : '#6b7280'
                  }}
                />
                <span>{item.label}</span>
              </>
            )}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
};

export default Sidebar;