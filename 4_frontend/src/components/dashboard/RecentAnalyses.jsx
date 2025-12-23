import { format } from 'date-fns';
import { es } from 'date-fns/locale';
import Card from '@/components/common/Card';
import Badge from '@/components/common/Badge';

const RecentAnalyses = ({ analyses = [] }) => {
  const formatType = (type) => {
    const types = {
      'buzo_mujer_jogger': 'Buzo mujer jogger',
      'buzo_mujer_palazzo': 'Buzo mujer palazzo',
      'buzo_varon': 'Buzo varón',
      'polera_unisex': 'Polera unisex',
    };
    return types[type] || type;
  };

  return (
    <Card>
      <Card.Header>
        <h2 className="text-lg font-semibold text-gray-900">Análisis Recientes</h2>
      </Card.Header>
      <Card.Content className="p-0">
        <div className="divide-y divide-gray-200">
          {analyses.length === 0 ? (
            <div className="px-6 py-8 text-center text-gray-500">
              No hay análisis recientes
            </div>
          ) : (
            analyses.map((analysis) => (
              <div key={analysis.id} className="px-6 py-4 hover:bg-gray-50 transition-colors">
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <p className="text-sm font-medium text-gray-900">
                      {formatType(analysis.predicted_class)}
                    </p>
                    <p className="text-xs text-gray-500 mt-1">
                      {format(new Date(analysis.created_at), "d MMM yyyy, HH:mm", { locale: es })}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant={analysis.confidence >= 90 ? 'success' : 'warning'}>
                      {Math.round(analysis.confidence)}%
                    </Badge>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </Card.Content>
    </Card>
  );
};

export default RecentAnalyses;
