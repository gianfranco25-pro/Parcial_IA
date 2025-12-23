import { useState, useRef, useEffect } from 'react';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Select from '../../components/common/Select';
import Badge from '../../components/common/Badge';
import Loading from '../../components/common/Loading';
import { useToast } from '../../hooks/useToast';
import { useAuth } from '../../hooks/useAuth';
import analysisService from '../../services/analysisService';
import inventoryService from '../../services/inventoryService';
import settingsService from '../../services/settingsService';
import { formatProductType, formatConfidence } from '../../utils/formatters';
import IconCampana from '../../assets/icons/Campana.svg';
import IconPerfilMujer from '../../assets/icons/Perfil_Mujer.svg';
import IconEncenderCamara from '../../assets/icons/Encender_Camara.svg';
import IconSubirImagen from '../../assets/icons/Subir_imagen.svg';
import ImageAnalizar from '../../assets/images/Analizar_prenda_imagen.svg';
import PollerasFondo from '../../assets/images/Poleras_fondo de imagen de prenda.svg';

const AnalyzePage = () => {
  const { user } = useAuth();
  const [image, setImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [manualType, setManualType] = useState('');
  const [selectedSize, setSelectedSize] = useState('');  // Nueva talla
  const [registering, setRegistering] = useState(false);
  const [cameraActive, setCameraActive] = useState(false);
  const [confidenceThreshold, setConfidenceThreshold] = useState(85);
  const fileInputRef = useRef(null);
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const { showSuccess, showError } = useToast();

  useEffect(() => {
    // Cargar configuración
    const loadSettings = async () => {
      try {
        const settings = await settingsService.getSettings();
        setConfidenceThreshold(settings.confidence_threshold || 85);
      } catch (error) {
        console.error('Error loading settings:', error);
      }
    };
    loadSettings();

    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
      }
    };
  }, []);

  useEffect(() => {
    if (cameraActive && streamRef.current && videoRef.current) {
      videoRef.current.srcObject = streamRef.current;
    }
  }, [cameraActive]);

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      processFile(file);
    }
  };

  const processFile = async (file) => {
    setImage(file);
    const reader = new FileReader();
    reader.onloadend = () => {
      setImagePreview(reader.result);
    };
    reader.readAsDataURL(file);
    setResult(null);
  };

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { facingMode: 'environment' } 
      });
      
      streamRef.current = stream;
      setCameraActive(true);
    } catch (error) {
      showError('No se pudo acceder a la cámara');
      console.error('Camera error:', error);
    }
  };

  const capturePhoto = () => {
    if (videoRef.current) {
      const canvas = document.createElement('canvas');
      canvas.width = videoRef.current.videoWidth;
      canvas.height = videoRef.current.videoHeight;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(videoRef.current, 0, 0);
      
      canvas.toBlob((blob) => {
        const file = new File([blob], 'camera-photo.jpg', { type: 'image/jpeg' });
        processFile(file);
        stopCamera();
      }, 'image/jpeg');
    }
  };

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
    setCameraActive(false);
  };

  const analyzeImage = async () => {
    if (!image) {
      showError('Por favor seleccione una imagen');
      return;
    }

    try {
      setAnalyzing(true);
      const formData = new FormData();
      formData.append('image', image);

      const response = await analysisService.analyzeImage(formData);
      setResult(response);

      // Usar umbral de configuración
      const confidencePercentage = response.confidence * 100;
      if (confidencePercentage >= confidenceThreshold) {
        showSuccess(`Detectado: ${formatProductType(response.predicted_class)} con ${formatConfidence(response.confidence)} de confianza`);
      } else {
        showSuccess('Análisis completado. Por favor, verifique y confirme el tipo.');
      }
    } catch (error) {
      showError(error.response?.data?.message || 'Error al analizar la imagen');
    } finally {
      setAnalyzing(false);
    }
  };

  const registerToInventory = async () => {
    if (!result) return;

    // Usar el umbral de configuración en lugar de 90% hardcodeado
    const confidencePercentage = result.confidence * 100;
    if (confidencePercentage < confidenceThreshold && !manualType) {
      showError('Por favor seleccione el tipo correcto de prenda');
      return;
    }

    // Validar que se haya seleccionado una talla
    if (!selectedSize) {
      showError('Por favor seleccione una talla');
      return;
    }

    try {
      setRegistering(true);
      const typeToRegister = confidencePercentage >= confidenceThreshold ? result.predicted_class : manualType;

      // 1. Confirmar/corregir el tipo final en el análisis (si hay analysis_id)
      if (result.analysis_id) {
        await analysisService.confirmAnalysis(result.analysis_id, typeToRegister);
      }

      // 2. Agregar al inventario usando el class_name y talla
      await inventoryService.addStock(typeToRegister, 1, 'Análisis IA - Clasificación automática', selectedSize);

      showSuccess(`Prenda registrada exitosamente en el inventario (Talla ${selectedSize})`);
      
      // Reset form
      setImage(null);
      setImagePreview(null);
      setResult(null);
      setManualType('');
      setSelectedSize('');
    } catch (error) {
      showError(error.response?.data?.message || 'Error al registrar en inventario');
    } finally {
      setRegistering(false);
    }
  };

  const reset = () => {
    setImage(null);
    setImagePreview(null);
    setResult(null);
    setManualType('');
    setSelectedSize('');
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="min-h-screen bg-white">
      {/* Header con Perfil */}
      <div className="flex items-center justify-between px-6 py-6 border-b border-gray-100">
        <div>
          <h1 className="text-4xl font-bold text-gray-900">Analizar prenda</h1>
          <p className="text-gray-600 text-sm mt-1">Sube una imagen para clasificar automáticamente.</p>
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
              <p className="text-xs text-gray-500">Analizador</p>
            </div>
            <div className="w-12 h-12 rounded-full overflow-hidden border-2 border-gray-200">
              <img src={IconPerfilMujer} alt="Perfil" className="w-full h-full object-cover" />
            </div>
          </div>
        </div>
      </div>

      {/* Contenido Principal */}
      <div className="p-6 max-w-7xl mx-auto">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Sección Izquierda - Captura de Imagen */}
          <div className="flex flex-col h-full">
            {!cameraActive ? (
              <div className="bg-white border border-gray-300 rounded-2xl p-4 md:p-6 flex flex-col gap-4 w-full max-w-2xl mx-auto lg:mx-0 min-h-[600px] lg:min-h-[699px]">
                {/* Título */}
                <h2 className="text-xl font-semibold text-gray-900">Imagen de prenda</h2>

                {/* Área de Preview - Grande y clara */}
                <div className="bg-white overflow-hidden flex items-center justify-center flex-1 relative">
                  {imagePreview ? (
                    <img
                      src={imagePreview}
                      alt="Preview"
                      className="w-full h-full object-contain"
                    />
                  ) : (
                    <div className="flex flex-col items-center justify-center p-8 text-center w-full h-full relative">
                      {/* Fondo de prendas con transparencia y borde punteado */}
                      <img 
                        src={PollerasFondo} 
                        alt="Fondo" 
                        className="absolute inset-0 w-full h-full object-cover border-4 border-dashed border-gray-400 rounded-lg"
                        style={{ opacity: 0.35 }}
                      />
                      {/* Imagen de análisis encima */}
                      <img 
                        src={ImageAnalizar} 
                        alt="Analizar" 
                        className="relative z-10 w-48 h-48 object-contain"
                      />
                    </div>
                  )}
                </div>

                {/* Botones de Acción */}
                <div className="grid grid-cols-2 gap-4">
                  <button
                    onClick={startCamera}
                    className="flex items-center justify-center gap-2 px-4 py-3 bg-purple-600 text-white font-medium rounded-lg hover:bg-purple-700 transition"
                  >
                    <img src={IconEncenderCamara} alt="Cámara" className="w-5 h-5" />
                    Encender cámara
                  </button>

                  <button
                    onClick={() => fileInputRef.current?.click()}
                    className="flex items-center justify-center gap-2 px-4 py-3 bg-purple-600 text-white font-medium rounded-lg hover:bg-purple-700 transition"
                  >
                    <img src={IconSubirImagen} alt="Subir" className="w-5 h-5" />
                    Subir imagen
                  </button>
                </div>

                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  onChange={handleFileSelect}
                  className="hidden"
                />

                {image && !result && (
                  <button
                    onClick={analyzeImage}
                    disabled={analyzing}
                    className="w-full px-4 py-3 bg-purple-600 text-white font-medium rounded-lg hover:bg-purple-700 transition disabled:opacity-50"
                  >
                    {analyzing ? 'Analizando...' : 'Analizar Imagen'}
                  </button>
                )}

                {image && (
                  <button
                    onClick={reset}
                    className="w-full px-4 py-3 bg-gray-100 text-gray-700 font-medium rounded-lg hover:bg-gray-200 transition"
                  >
                    Limpiar
                  </button>
                )}
              </div>
            ) : (
              <div className="bg-white border border-gray-300 rounded-2xl p-4 md:p-6 flex flex-col gap-4 w-full max-w-2xl mx-auto lg:mx-0 min-h-[600px] lg:min-h-[699px]">
                {/* Título */}
                <h2 className="text-xl font-semibold text-gray-900">Imagen de prenda</h2>
                
                {/* Video Preview */}
                <div className="bg-black rounded-lg overflow-hidden flex items-center justify-center" style={{ flex: '1 1 auto', minHeight: '500px' }}>
                  <video
                    ref={videoRef}
                    autoPlay
                    playsInline
                    muted
                    className="w-full h-full object-cover"
                  />
                </div>

                {/* Botones de Video */}
                <div className="grid grid-cols-2 gap-4">
                  <button
                    onClick={capturePhoto}
                    className="px-4 py-3 bg-purple-600 text-white font-medium rounded-lg hover:bg-purple-700 transition"
                  >
                    Capturar
                  </button>

                  <button
                    onClick={stopCamera}
                    className="px-4 py-3 bg-gray-200 text-gray-700 font-medium rounded-lg hover:bg-gray-300 transition"
                  >
                    Cancelar
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Sección Derecha - Resultado */}
          <div className="flex flex-col h-full">
            {!result ? (
              <div className="bg-white border border-gray-300 rounded-2xl p-4 md:p-6 flex flex-col gap-4 w-full max-w-2xl mx-auto lg:mx-0 min-h-[600px] lg:min-h-[699px]">
                <h2 className="text-xl font-semibold text-gray-900">Resultado del análisis</h2>
                <div className="flex-1 flex items-center justify-center">
                  <div className="flex flex-col items-center justify-center">
                    <svg
                      className="w-20 h-20 text-gray-300 mb-4"
                      fill="none"
                      viewBox="0 0 24 24"
                      stroke="currentColor"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={1.5}
                        d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
                      />
                    </svg>
                    <p className="text-gray-500 text-center">Sube una imagen o enciende la cámara para ver los resultados.</p>
                  </div>
                </div>
              </div>
            ) : (
              <div className="bg-white border border-gray-300 rounded-2xl p-4 md:p-6 flex flex-col gap-4 w-full max-w-2xl mx-auto lg:mx-0 min-h-[600px] lg:min-h-[699px]">
                <h2 className="text-xl font-semibold text-gray-900">Resultado del análisis</h2>
                <div className="flex-1 overflow-y-auto space-y-6">
                {/* Resultado Principal */}
                <div className="bg-white border border-purple-200 rounded-lg p-4">
                  <p className="text-sm text-gray-600 mb-2">Clasificación</p>
                  <div className="flex items-baseline justify-between">
                    <p className="text-2xl font-bold text-gray-900">
                      {formatProductType(result.predicted_class)}
                    </p>
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                      (result.confidence * 100) >= confidenceThreshold
                        ? 'bg-green-100 text-green-700'
                        : 'bg-yellow-100 text-yellow-700'
                    }`}>
                      {formatConfidence(result.confidence)}
                    </span>
                  </div>
                </div>

                {/* Alerta de confianza baja */}
                {(result.confidence * 100) < confidenceThreshold && (
                  <div className="bg-white border border-yellow-300 rounded-lg p-4">
                    <div className="flex gap-3 mb-4">
                      <svg
                        className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
                        />
                      </svg>
                      <div>
                        <p className="text-sm font-semibold text-yellow-900">Verificación requerida</p>
                        <p className="text-sm text-yellow-700 mt-1">Selecciona el tipo correcto:</p>
                      </div>
                    </div>
                    <select
                      value={manualType}
                      onChange={(e) => setManualType(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg text-gray-900 focus:outline-none focus:ring-2 focus:ring-purple-500"
                    >
                      <option value="">Seleccionar tipo correcto</option>
                      <option value="buzo_mujer_jogger">Buzo Mujer Jogger</option>
                      <option value="buzo_mujer_palazzo">Buzo Mujer Palazzo</option>
                      <option value="buzo_varon">Buzo Varón</option>
                      <option value="polera_unisex">Polera Unisex</option>
                    </select>
                  </div>
                )}

                {/* Alerta de confianza alta */}
                {(result.confidence * 100) >= confidenceThreshold && (
                  <div className="bg-white border border-green-300 rounded-lg p-4">
                    <div className="flex gap-3">
                      <svg
                        className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                        />
                      </svg>
                      <div>
                        <p className="text-sm font-semibold text-green-900">Alta confianza</p>
                        <p className="text-sm text-green-700">La clasificación es confiable.</p>
                      </div>
                    </div>
                  </div>
                )}

                {/* Todas las predicciones */}
                {result.all_predictions && (
                  <div>
                    <p className="text-sm font-semibold text-gray-900 mb-3">Todas las predicciones</p>
                    <div className="space-y-3">
                      {Object.entries(result.all_predictions)
                        .sort(([, a], [, b]) => b - a)
                        .map(([type, confidence]) => (
                          <div key={type}>
                            <div className="flex justify-between items-center mb-1">
                              <span className="text-sm text-gray-600">{formatProductType(type)}</span>
                              <span className="text-sm font-medium text-gray-900">{formatConfidence(confidence)}</span>
                            </div>
                            <div className="w-full bg-gray-200 rounded-full h-2">
                              <div
                                className="bg-purple-600 h-2 rounded-full transition-all"
                                style={{ width: `${confidence * 100}%` }}
                              />
                            </div>
                          </div>
                        ))}
                    </div>
                  </div>
                )}

                {/* Selector de Talla */}
                <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
                  <div className="flex items-start gap-3 mb-3">
                    <svg
                      className="w-5 h-5 text-purple-600 flex-shrink-0 mt-0.5"
                      fill="none"
                      viewBox="0 0 24 24"
                      stroke="currentColor"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"
                      />
                    </svg>
                    <div className="flex-1">
                      <label className="block text-sm font-semibold text-purple-900 mb-1">
                        ¿Qué talla es esta prenda?
                      </label>
                      <p className="text-sm text-purple-700">Selecciona la talla para registrar en el inventario</p>
                    </div>
                  </div>
                  <select
                    value={selectedSize}
                    onChange={(e) => setSelectedSize(e.target.value)}
                    className="w-full px-3 py-2.5 border-2 border-purple-300 rounded-lg text-gray-900 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-purple-500 bg-white"
                  >
                    <option value="">-- Selecciona una talla --</option>
                    <option value="S">S (Pequeña)</option>
                    <option value="M">M (Mediana)</option>
                    <option value="L">L (Grande)</option>
                    <option value="XL">XL (Extra Grande)</option>
                  </select>
                  {!selectedSize && (
                    <p className="text-xs text-purple-600 mt-2">
                      ⚠️ Debes seleccionar una talla para continuar
                    </p>
                  )}
                </div>

                {/* Botón de registro */}
                <button
                  onClick={registerToInventory}
                  disabled={registering || ((result.confidence * 100) < confidenceThreshold && !manualType) || !selectedSize}
                  className="w-full px-4 py-3 bg-purple-600 text-white font-medium rounded-lg hover:bg-purple-700 transition disabled:opacity-50"
                >
                  {registering ? 'Registrando...' : 'Registrar en Inventario'}
                </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalyzePage;
