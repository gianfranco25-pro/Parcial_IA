import { useState } from 'react';
import Input from '@/components/common/Input';
import Select from '@/components/common/Select';
import Button from '@/components/common/Button';

const SalesForm = ({ onSubmit, loading = false }) => {
  const [formData, setFormData] = useState({
    product_class: '',
    size: '',
    quantity: 1,
    unit_price: '',
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  const clothingTypes = [
    { value: '', label: 'Seleccionar tipo' },
    { value: 'buzo_mujer_jogger', label: 'Buzo Mujer Jogger' },
    { value: 'buzo_mujer_palazzo', label: 'Buzo Mujer Palazzo' },
    { value: 'buzo_varon', label: 'Buzo Varón' },
    { value: 'polera_unisex', label: 'Polera Unisex' },
  ];

  const sizes = [
    { value: '', label: 'Seleccionar talla' },
    { value: 'S', label: 'S (Pequeña)' },
    { value: 'M', label: 'M (Mediana)' },
    { value: 'L', label: 'L (Grande)' },
    { value: 'XL', label: 'XL (Extra Grande)' },
  ];

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <Select
        label="Tipo de prenda"
        name="product_class"
        options={clothingTypes}
        value={formData.product_class}
        onChange={handleChange}
        required
      />

      <Select
        label="Talla"
        name="size"
        options={sizes}
        value={formData.size}
        onChange={handleChange}
        required
      />

      <Input
        label="Cantidad"
        type="number"
        name="quantity"
        value={formData.quantity}
        onChange={handleChange}
        min="1"
        required
      />

      <Input
        label="Precio Unitario"
        type="number"
        name="unit_price"
        value={formData.unit_price}
        onChange={handleChange}
        min="0"
        step="0.01"
        placeholder="0.00"
        required
      />

      <Button
        type="submit"
        variant="primary"
        className="w-full"
        loading={loading}
        disabled={loading}
      >
        Registrar Venta
      </Button>
    </form>
  );
};

export default SalesForm;
