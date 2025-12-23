import { useState, useRef } from 'react';
import Button from '@/components/common/Button';
import CamaraIcon from '@/assets/icons/Camara.svg';
import SubirIcon from '@/assets/icons/Subir.svg';

const ImageUploader = ({ onImageSelect, disabled = false }) => {
  const fileInputRef = useRef(null);
  const videoRef = useRef(null);
  const [cameraActive, setCameraActive] = useState(false);

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      onImageSelect(file);
    }
  };

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        setCameraActive(true);
      }
    } catch (error) {
      alert('No se pudo acceder a la cámara');
    }
  };

  const capturePhoto = () => {
    if (videoRef.current) {
      const canvas = document.createElement('canvas');
      canvas.width = videoRef.current.videoWidth;
      canvas.height = videoRef.current.videoHeight;
      canvas.getContext('2d').drawImage(videoRef.current, 0, 0);
      
      canvas.toBlob((blob) => {
        const file = new File([blob], 'captured-photo.jpg', { type: 'image/jpeg' });
        onImageSelect(file);
        stopCamera();
      }, 'image/jpeg');
    }
  };

  const stopCamera = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      videoRef.current.srcObject.getTracks().forEach(track => track.stop());
      setCameraActive(false);
    }
  };

  if (cameraActive) {
    return (
      <div className="relative w-full">
        <video ref={videoRef} autoPlay className="w-full rounded-lg" />
        <div className="mt-4 flex gap-2 justify-center">
          <Button onClick={capturePhoto} variant="primary">
            Capturar Foto
          </Button>
          <Button onClick={stopCamera} variant="secondary">
            Cancelar
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex gap-3">
      <Button 
        onClick={startCamera} 
        variant="primary" 
        className="flex-1"
        icon={CamaraIcon}
        disabled={disabled}
      >
        Encender cámara
      </Button>
      <Button 
        onClick={() => fileInputRef.current?.click()} 
        variant="primary" 
        className="flex-1"
        icon={SubirIcon}
        disabled={disabled}
      >
        Subir imagen
      </Button>
      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        onChange={handleFileSelect}
        className="hidden"
      />
    </div>
  );
};

export default ImageUploader;
