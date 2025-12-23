import { useState, useEffect } from 'react';
import Badge from '@/components/common/Badge';
import ProgressBar from '@/components/common/ProgressBar';
import Select from '@/components/common/Select';
import Button from '@/components/common/Button';
import PlaceholderPrenda from '@/assets/images/Placeholder_prenda.svg';
import settingsService from '@/services/settingsService';

const ResultsPanel = ({ 
  result, 
  analyzing,
  manualType,
  setManualType,
  onRegister,
  onReset,
  registering 
}) => {
  const [confidenceThreshold, setConfidenceThreshold] = useState(85);

  // Cargar umbral de confianza de la configuración
  useEffect(() => {
    const loadSettings = async () => {
      try {
        const settings = await settingsService.getSettings();
        setConfidenceThreshold(settings.confidence_threshold || 85);
      } catch (error) {
        console.error('Error loading settings:', error);
      }
    };
    loadSettings();
  }, []);

  const formatType = (type) => {
    const types = {
      'buzo_mujer_jogger': 'Buzo mujer jogger',
      'buzo_mujer_palazzo': 'Buzo mujer palazzo',
      'buzo_varon': 'Buzo varón',
      'polera_unisex': 'Polera unisex',
    };
    return types[type] || type;
  };

  const clothingTypes = [
    { value: '', label: 'Seleccionar tipo correcto' },
    { value: 'buzo_mujer_jogger', label: 'Buzo Mujer Jogger' },
    { value: 'buzo_mujer_palazzo', label: 'Buzo Mujer Palazzo' },
    { value: 'buzo_varon', label: 'Buzo Varón' },
    { value: 'polera_unisex', label: 'Polera Unisex' },
  ];

  if (analyzing) {
    return (
      <div className="flex flex-col items-center justify-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mb-4"></div>
        <p className="text-gray-600">Analizando imagen...</p>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="flex flex-col items-center justify-center py-12">
        <img src={PlaceholderPrenda} alt="Placeholder" className="w-32 h-32 mb-4 opacity-50" />
        <p className="text-gray-500 text-center">
          Sube una imagen o enciende la cámara para comenzar el análisis
        </p>
      </div>
    );
  }

  // Usar el umbral de configuración en lugar de 90% hardcodeado
  const needsManualReview = result.confidence < confidenceThreshold;
  const isAutomatic = result.confidence >= confidenceThreshold;

  return (
    <div className="space-y-6">
      {/* Predicted Type */}
      <div>
        <p className="text-sm text-gray-600 mb-2">Tipo predicho</p>
        <Badge variant="primary" size="lg" className="text-base">
          {formatType(result.predicted_class)}
        </Badge>
      </div>

      {/* Confidence Bar */}
      <div>
        <ProgressBar
          value={Math.round(result.confidence)}
          label="Nivel de confianza"
          variant={needsManualReview ? 'warning' : 'success'}
        />
      </div>

      {/* Status Badges */}
      <div className="flex gap-2">
        {needsManualReview ? (
          <>
            <Badge variant="warning" size="lg">REVISIÓN</Badge>
            <Badge variant="warning" size="lg" className="bg-orange-50 text-orange-700">
              Requiere revisión manual
            </Badge>
          </>
        ) : (
          <>
            <Badge variant="success" size="lg">AUTO</Badge>
            <Badge variant="success" size="lg">
              Clasificación automática
            </Badge>
          </>
        )}
      </div>

      {/* Manual Type Selection (only if confidence < 90%) */}
      {needsManualReview && (
        <div>
          <Select
            label="Confirmar tipo de prenda"
            options={clothingTypes}
            value={manualType}
            onChange={(e) => setManualType(e.target.value)}
          />
        </div>
      )}

      {/* Action Buttons */}
      <div className="flex gap-3 pt-4">
        {needsManualReview && (
          <Button
            onClick={onRegister}
            variant="primary"
            className="flex-1"
            loading={registering}
            disabled={registering || !manualType}
          >
            Registrar en inventario
          </Button>
        )}
        <Button
          onClick={onReset}
          variant="secondary"
          className={needsManualReview ? 'flex-1' : 'w-full'}
        >
          Reiniciar
        </Button>
      </div>
    </div>
  );
};

export default ResultsPanel;
