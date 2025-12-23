import { useState, useEffect } from 'react';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Modal from '../../components/common/Modal';
import Badge from '../../components/common/Badge';
import Loading from '../../components/common/Loading';
import { useToast } from '../../hooks/useToast';
import { useAuth } from '../../hooks/useAuth';
import salesService from '../../services/salesService';
import inventoryService from '../../services/inventoryService';
import { formatDate, formatNumber, formatProductType } from '../../utils/formatters';
import IconPerfilMujer from '../../assets/icons/Perfil_Mujer.svg';

const SalesPage = () => {
  const { user, loading: authLoading } = useAuth();
  const [loading, setLoading] = useState(true);
  const [sales, setSales] = useState([]);
  const [inventory, setInventory] = useState([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [formData, setFormData] = useState({
    product_class: '',
    size: '',
    quantity: 1,
  });
  const { showSuccess, showError } = useToast();

  const sizes = [
    { value: '', label: 'Seleccionar talla' },
    { value: 'S', label: 'S (Pequeña)' },
    { value: 'M', label: 'M (Mediana)' },
    { value: 'L', label: 'L (Grande)' },
    { value: 'XL', label: 'XL (Extra Grande)' },
  ];

  useEffect(() => {
    console.log('💰 SalesPage: authLoading =', authLoading, 'user =', user?.username);
    
    if (authLoading) {
      console.log('   ⏳ Autenticación aún cargando, esperando...');
      return;
    }
    
    if (!user) {
      console.log('   ❌ No hay usuario autenticado, no cargando datos');
      setLoading(false);
      return;
    }
    
    console.log('   ✅ Autenticación lista, cargando datos');
    loadData();
  }, [authLoading, user]);

  const loadData = async () => {
    try {
      setLoading(true);
      
      console.log('💰 Cargando datos de ventas...');
      console.log('   Token en localStorage:', localStorage.getItem('token') ? 'SÍ EXISTE' : 'NO EXISTE');
      console.log('   Usuario actual:', user);
      
      // Cargar inventario y ventas por separado para que uno no bloquee al otro
      let salesData = [];
      let inventoryData = [];
      
      try {
        inventoryData = await inventoryService.getAll();
        console.log('   ✅ Inventario cargado:', inventoryData);
      } catch (invError) {
        console.error('   ❌ Error al cargar inventario:', invError);
        showError('Error al cargar inventario');
      }
      
      try {
        salesData = await salesService.getAll();
        console.log('   ✅ Ventas cargadas:', salesData);
      } catch (salesError) {
        console.error('   ❌ Error al cargar ventas:', salesError);
        showError('Error al cargar ventas');
      }
      
      setSales(salesData);
      setInventory(inventoryData);
    } catch (error) {
      console.error('   ❌ Error general al cargar datos:', error);
      showError('Error al cargar datos');
    } finally {
      setLoading(false);
    }
  };

  const productTypes = [
    { value: '', label: 'Seleccionar tipo' },
    ...inventory.map((item) => ({
      value: item.class_name,
      label: item.display_name || formatProductType(item.class_name),
    })),
  ];
  
  // Debug: ver qué hay en inventory
  console.log('📦 Inventory para dropdown:', inventory);
  console.log('📦 ProductTypes generados:', productTypes);

  // Obtener el precio unitario del inventario
  const getUnitPrice = () => {
    if (!formData.product_class) return 0;
    const item = inventory.find(i => i.class_name === formData.product_class);
    return item ? parseFloat(item.unit_price) : 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const unitPrice = getUnitPrice();
      
      if (unitPrice === 0) {
        showError('No se pudo obtener el precio del producto');
        return;
      }
      
      // Mapear campos al formato que espera el backend
      const saleData = {
        product_class: formData.product_class,
        quantity: formData.quantity,
        unit_price: unitPrice,
        size: formData.size,
        payment_method: 'cash', // Valor por defecto
        discount_percent: 0 // Sin descuento por defecto
      };
      
      await salesService.create(saleData);
      showSuccess('Venta registrada exitosamente');
      setIsModalOpen(false);
      setFormData({ product_class: '', size: '', quantity: 1 });
      loadData();
    } catch (error) {
      showError(error.response?.data?.error || error.response?.data?.message || 'Error al registrar venta');
    }
  };

  if (loading) {
    return <Loading />;
  }

  return (
    <div className="space-y-6">
        {/* Header con Perfil */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold text-gray-900">Ventas</h1>
            <p className="text-gray-600 text-sm mt-1">Registra y consulta las ventas de prendas</p>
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
                <p className="text-xs text-gray-500">Vendedor</p>
              </div>
              <div className="w-12 h-12 rounded-full overflow-hidden border-2 border-gray-200">
                <img src={IconPerfilMujer} alt="Perfil" className="w-full h-full object-cover" />
              </div>
            </div>
          </div>
        </div>

        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Historial de Ventas</h2>
            <p className="text-gray-600">Lista de todas tus ventas registradas</p>
          </div>
          <Button variant="primary" onClick={() => setIsModalOpen(true)}>
            <svg className="w-5 h-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            Nueva Venta
          </Button>
        </div>

        <Card>
          <div className="space-y-3">
            {sales.length === 0 ? (
              <div className="text-center py-12">
                <svg className="w-12 h-12 mx-auto text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                <p className="mt-2 text-gray-500">No hay ventas registradas</p>
              </div>
            ) : (
              sales.map((sale) => (
                <div key={sale.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                  <div className="flex-1">
                    <div className="flex items-center gap-3">
                      <h3 className="font-medium text-gray-900">
                        {sale.product_display_name || formatProductType(sale.product_class)}
                      </h3>
                      <Badge>Talla {sale.size}</Badge>
                      <Badge variant="secondary">Cant: {sale.quantity}</Badge>
                    </div>
                    <p className="text-sm text-gray-500 mt-1">
                      {formatDate(sale.sale_date, true)}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-lg font-bold text-gray-900">
                      ${formatNumber(sale.final_price || 0)}
                    </p>
                  </div>
                </div>
              ))
            )}
          </div>
        </Card>

        {/* Modal Nueva Venta */}
        <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} title="Nueva Venta">
          <form onSubmit={handleSubmit} className="space-y-4">
            <Select
              label="Tipo de Prenda"
              value={formData.product_class}
              onChange={(e) => setFormData({ ...formData, product_class: e.target.value })}
              options={productTypes}
              required
            />
            <Select
              label="Talla"
              value={formData.size}
              onChange={(e) => setFormData({ ...formData, size: e.target.value })}
              options={sizes}
              required
            />
            <Input
              label="Cantidad"
              type="number"
              min="1"
              value={formData.quantity}
              onChange={(e) => setFormData({ ...formData, quantity: parseInt(e.target.value) || 1 })}
              required
            />
            
            {/* Mostrar precio total calculado */}
            {formData.product_class && (
              <div className="p-4 bg-purple-50 rounded-lg border border-purple-200">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium text-gray-700">Precio Unitario:</span>
                  <span className="text-lg font-bold text-purple-600">${formatNumber(getUnitPrice())}</span>
                </div>
                <div className="flex justify-between items-center mt-2 pt-2 border-t border-purple-200">
                  <span className="text-base font-semibold text-gray-900">Total a Pagar:</span>
                  <span className="text-xl font-bold text-purple-700">${formatNumber(getUnitPrice() * formData.quantity)}</span>
                </div>
              </div>
            )}
            
            <div className="flex justify-end gap-2 pt-4">
              <Button type="button" variant="ghost" onClick={() => setIsModalOpen(false)}>
                Cancelar
              </Button>
              <Button type="submit" variant="primary">
                Registrar Venta
              </Button>
            </div>
          </form>
        </Modal>
      </div>
  );
};

export default SalesPage;
