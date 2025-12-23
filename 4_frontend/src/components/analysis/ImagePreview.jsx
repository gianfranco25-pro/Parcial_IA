import PlaceholderPrenda from '@/assets/images/Placeholder_prenda.svg';

const ImagePreview = ({ image, placeholder = true }) => {
  if (!image && placeholder) {
    return (
      <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 flex items-center justify-center bg-gray-50 min-h-[300px]">
        <div className="text-center">
          <img src={PlaceholderPrenda} alt="Placeholder" className="w-32 h-32 mx-auto mb-4 opacity-50" />
          <p className="text-gray-500">Sube una imagen o enciende la cámara</p>
        </div>
      </div>
    );
  }

  if (!image) {
    return null;
  }

  return (
    <div className="border-2 border-gray-300 rounded-lg p-4 flex items-center justify-center bg-gray-50 min-h-[300px]">
      <img 
        src={typeof image === 'string' ? image : URL.createObjectURL(image)} 
        alt="Preview" 
        className="max-h-[300px] rounded-lg object-contain"
      />
    </div>
  );
};

export default ImagePreview;
