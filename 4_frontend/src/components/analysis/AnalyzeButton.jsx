import Button from '@/components/common/Button';

const AnalyzeButton = ({ onClick, disabled = false, loading = false }) => {
  return (
    <Button
      onClick={onClick}
      variant="primary"
      className="w-full"
      loading={loading}
      disabled={disabled || loading}
    >
      {loading ? 'Analizando...' : 'Analizar Prenda'}
    </Button>
  );
};

export default AnalyzeButton;
