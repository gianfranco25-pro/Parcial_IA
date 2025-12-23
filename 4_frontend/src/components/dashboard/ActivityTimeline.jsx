import { format } from 'date-fns';
import { es } from 'date-fns/locale';
import Card from '@/components/common/Card';

const ActivityTimeline = ({ activities = [] }) => {
  const getActivityIcon = (action) => {
    const icons = {
      analyze: '🔍',
      register: '📦',
      sale: '💰',
      update: '✏️',
      delete: '🗑️',
    };
    return icons[action] || '📝';
  };

  const getActivityColor = (action) => {
    const colors = {
      analyze: 'bg-blue-100 text-blue-800',
      register: 'bg-green-100 text-green-800',
      sale: 'bg-purple-100 text-purple-800',
      update: 'bg-yellow-100 text-yellow-800',
      delete: 'bg-red-100 text-red-800',
    };
    return colors[action] || 'bg-gray-100 text-gray-800';
  };

  return (
    <Card>
      <Card.Header>
        <h2 className="text-lg font-semibold text-gray-900">Actividad Reciente</h2>
      </Card.Header>
      <Card.Content>
        <div className="space-y-4">
          {activities.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              No hay actividad reciente
            </div>
          ) : (
            activities.map((activity, index) => (
              <div key={index} className="flex items-start gap-3">
                <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${getActivityColor(activity.action)}`}>
                  <span className="text-sm">{getActivityIcon(activity.action)}</span>
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900">{activity.description}</p>
                  <p className="text-xs text-gray-500 mt-1">
                    {activity.user} • {format(new Date(activity.timestamp), "d MMM, HH:mm", { locale: es })}
                  </p>
                </div>
              </div>
            ))
          )}
        </div>
      </Card.Content>
    </Card>
  );
};

export default ActivityTimeline;
