import { format } from 'date-fns';
import { es } from 'date-fns/locale';
import Badge from '@/components/common/Badge';

const SalesList = ({ sales = [] }) => {
  const formatType = (type) => {
    const types = {
      'buzo_mujer_jogger': 'Buzo mujer jogger',
      'buzo_mujer_palazzo': 'Buzo mujer palazzo',
      'buzo_varon': 'Buzo varón',
      'polera_unisex': 'Polera unisex',
    };
    return types[type] || type;
  };

  const formatPrice = (price) => {
    return new Intl.NumberFormat('es-CL', {
      style: 'currency',
      currency: 'CLP',
    }).format(price);
  };

  return (
    <div className="overflow-x-auto">
      <table className="w-full">
        <thead className="bg-gray-50 border-b border-gray-200">
          <tr>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              ID
            </th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Fecha
            </th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Tipo
            </th>
            <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
              Talla
            </th>
            <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
              Cantidad
            </th>
            <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
              Precio
            </th>
            <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
              Estado
            </th>
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          {sales.length === 0 ? (
            <tr>
              <td colSpan="7" className="px-6 py-12 text-center text-gray-500">
                No se encontraron ventas
              </td>
            </tr>
          ) : (
            sales.map((sale) => (
              <tr key={sale.id} className="hover:bg-gray-50 transition-colors">
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className="text-sm font-mono text-gray-900">#{sale.id}</span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className="text-sm text-gray-900">
                    {format(new Date(sale.sale_date), "d MMM yyyy, HH:mm", { locale: es })}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className="text-sm text-gray-900">{sale.product_display_name || formatType(sale.product_class)}</span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-center">
                  <Badge variant="default">{sale.size}</Badge>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-center">
                  <span className="text-sm text-gray-900">{sale.quantity}</span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-right">
                  <span className="text-sm font-semibold text-gray-900">
                    {formatPrice(sale.final_price)}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-center">
                  <Badge variant={sale.is_cancelled ? 'danger' : 'success'}>
                    {sale.is_cancelled ? 'Cancelada' : 'Completada'}
                  </Badge>
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
};

export default SalesList;
