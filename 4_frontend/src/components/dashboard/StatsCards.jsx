import Card from '@/components/common/Card';

const StatsCards = ({ stats = [] }) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {stats.map((stat, index) => (
        <Card key={index}>
          <Card.Content className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600 mb-1">{stat.title}</p>
              <p className="text-3xl font-bold text-gray-900">{stat.value}</p>
              {stat.change && (
                <p className={`text-sm mt-1 ${stat.change > 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {stat.change > 0 ? '+' : ''}{stat.change}%
                </p>
              )}
            </div>
            {stat.icon && (
              <div className={`${stat.bgColor} p-3 rounded-lg`}>
                <img src={stat.icon} alt={stat.title} className={`w-8 h-8 ${stat.color}`} />
              </div>
            )}
          </Card.Content>
        </Card>
      ))}
    </div>
  );
};

export default StatsCards;
