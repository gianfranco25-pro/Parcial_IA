import Card from '@/components/common/Card';

const SalesStats = ({ stats = {} }) => {
  const formatPrice = (price) => {
    return new Intl.NumberFormat('es-CL', {
      style: 'currency',
      currency: 'CLP',
    }).format(price || 0);
  };

  const metrics = [
    {
      title: 'Ventas del Mes',
      value: stats.monthly_sales || 0,
      color: 'text-blue-600',
      bgColor: 'bg-blue-50',
    },
    {
      title: 'Ingresos del Mes',
      value: formatPrice(stats.monthly_revenue),
      color: 'text-green-600',
      bgColor: 'bg-green-50',
    },
    {
      title: 'Unidades Vendidas',
      value: stats.total_units || 0,
      color: 'text-purple-600',
      bgColor: 'bg-purple-50',
    },
    {
      title: 'Precio Promedio',
      value: formatPrice(stats.average_price),
      color: 'text-orange-600',
      bgColor: 'bg-orange-50',
    },
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {metrics.map((metric, index) => (
        <Card key={index}>
          <Card.Content>
            <p className="text-sm text-gray-600 mb-1">{metric.title}</p>
            <p className="text-2xl font-bold text-gray-900">{metric.value}</p>
          </Card.Content>
        </Card>
      ))}
    </div>
  );
};

export default SalesStats;
