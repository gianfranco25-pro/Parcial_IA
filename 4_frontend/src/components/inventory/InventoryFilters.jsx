import Input from '@/components/common/Input';
import Toggle from '@/components/common/Toggle';
import BuscarIcon from '@/assets/icons/Buscar.svg';

const InventoryFilters = ({ 
  search, 
  setSearch, 
  lowStockFilter, 
  setLowStockFilter 
}) => {
  return (
    <div className="flex flex-col md:flex-row gap-4 items-center">
      <div className="flex-1 w-full">
        <Input
          placeholder="Busca por tipo..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          icon={BuscarIcon}
        />
      </div>
      <Toggle
        checked={lowStockFilter}
        onChange={setLowStockFilter}
        label="Stock Bajo"
      />
    </div>
  );
};

export default InventoryFilters;
