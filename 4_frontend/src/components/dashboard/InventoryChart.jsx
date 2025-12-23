import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import Card from '@/components/common/Card';

const InventoryChart = ({ data = [], title = "Registros últimos 7 días" }) => {
  return (
    <Card>
      <Card.Header>
        <h2 className="text-lg font-semibold text-gray-900">{title}</h2>
      </Card.Header>
      <Card.Content className="h-80">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis dataKey="name" stroke="#6b7280" />
            <YAxis stroke="#6b7280" domain={[0, 100]} />
            <Tooltip 
              contentStyle={{ 
                backgroundColor: '#fff', 
                border: '1px solid #e5e7eb', 
                borderRadius: '8px' 
              }} 
            />
            <Legend />
            <Bar dataKey="Automático" fill="#9333ea" radius={[8, 8, 0, 0]} />
            <Bar dataKey="Revisión" fill="#c4b5fd" radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </Card.Content>
    </Card>
  );
};

export default InventoryChart;
