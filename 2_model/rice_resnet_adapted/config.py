"""
Clothing AI Classifier - Configuration File
============================================
Configuración centralizada para el modelo de clasificación de prendas

Basado en arquitectura ResNet adaptada para 4 clases de ropa:
- polera_unisex
- buzo_mujer_jogger
- buzo_varon
- buzo_mujer_palazzo
"""

import os
from pathlib import Path

# ============================================
# PATHS DEL PROYECTO
# ============================================

# Directorio raíz del proyecto
ROOT_DIR = Path(__file__).resolve().parent.parent.parent

# Directorios de dataset
DATASET_DIR = ROOT_DIR / "1_dataset"
RAW_IMAGES_DIR = DATASET_DIR / "raw_images"
ORGANIZED_DIR = DATASET_DIR / "organized"
TRAIN_DIR = ORGANIZED_DIR / "train"
VALIDATION_DIR = ORGANIZED_DIR / "validation"
DEFECT_DETECT_DIR = DATASET_DIR / "defectdetect_output"

# Directorios del modelo
MODEL_DIR = ROOT_DIR / "2_model"
TRAINED_MODEL_DIR = MODEL_DIR / "trained_model"
LOGS_DIR = MODEL_DIR / "logs"
TENSORBOARD_DIR = LOGS_DIR / "tensorboard"
NOTEBOOKS_DIR = MODEL_DIR / "notebooks"

# Crear directorios si no existen
TRAINED_MODEL_DIR.mkdir(parents=True, exist_ok=True)
TENSORBOARD_DIR.mkdir(parents=True, exist_ok=True)

# ============================================
# CLASES DE PRENDAS
# ============================================

# Nombres de las clases (deben coincidir con nombres de carpetas)
CLASS_NAMES = [
    "polera_unisex",
    "buzo_mujer_jogger",
    "buzo_varon",
    "buzo_mujer_palazzo"
]

# Nombres para visualización
CLASS_DISPLAY_NAMES = {
    "polera_unisex": "Polera Unisex",
    "buzo_mujer_jogger": "Buzo Mujer Jogger",
    "buzo_varon": "Buzo Varón",
    "buzo_mujer_palazzo": "Buzo Mujer Palazzo"
}

NUM_CLASSES = len(CLASS_NAMES)

# Mapeo de índices a nombres
CLASS_TO_IDX = {name: idx for idx, name in enumerate(CLASS_NAMES)}
IDX_TO_CLASS = {idx: name for name, idx in CLASS_TO_IDX.items()}

# ============================================
# PARÁMETROS DE IMAGEN
# ============================================

# Dimensiones de entrada del modelo
IMAGE_SIZE = (224, 224)  # ResNet standard input
IMAGE_HEIGHT = IMAGE_SIZE[0]
IMAGE_WIDTH = IMAGE_SIZE[1]
IMAGE_CHANNELS = 3  # RGB

# Normalización ImageNet (para transfer learning)
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]

# ============================================
# PARÁMETROS DE DATA AUGMENTATION
# ============================================

# Augmentations para entrenamiento
TRAIN_AUGMENTATION = {
    "rotation_range": 20,           # Rotación ±20 grados
    "width_shift_range": 0.2,       # Desplazamiento horizontal 20%
    "height_shift_range": 0.2,      # Desplazamiento vertical 20%
    "shear_range": 0.15,            # Transformación de cizallamiento
    "zoom_range": 0.2,              # Zoom in/out 20%
    "horizontal_flip": True,        # Volteo horizontal
    "vertical_flip": False,         # NO volteo vertical (prendas)
    "brightness_range": [0.8, 1.2], # Variación de brillo
    "fill_mode": "nearest"          # Relleno de píxeles
}

# Augmentations para validación (solo normalización)
VALIDATION_AUGMENTATION = {
    # Sin augmentation, solo rescale
}

# ============================================
# HIPERPARÁMETROS DEL MODELO
# ============================================

# Arquitectura base
MODEL_ARCHITECTURE = "ResNet50"  # Opciones: ResNet50, ResNet101, ResNet152

# Transfer Learning
USE_PRETRAINED = True            # Usar pesos de ImageNet
FREEZE_BASE_LAYERS = True        # Congelar capas base inicialmente
UNFREEZE_FROM_LAYER = 100        # Descongelar desde esta capa (fine-tuning)

# Capas finales personalizadas
DENSE_UNITS = [512, 256]         # Unidades en capas Dense
DROPOUT_RATE = 0.5               # Dropout para regularización
USE_BATCH_NORM = True            # Usar Batch Normalization

# Función de activación
ACTIVATION = "relu"              # relu, elu, selu
FINAL_ACTIVATION = "softmax"     # softmax para multi-clase

# ============================================
# HIPERPARÁMETROS DE ENTRENAMIENTO
# ============================================

# Entrenamiento
BATCH_SIZE = 32                  # Tamaño del batch (ajustar según GPU)
EPOCHS = 50                      # Número de épocas
INITIAL_LEARNING_RATE = 0.001    # Learning rate inicial
MIN_LEARNING_RATE = 1e-7         # Learning rate mínimo

# Optimizador
OPTIMIZER = "adam"               # adam, sgd, rmsprop
OPTIMIZER_PARAMS = {
    "beta_1": 0.9,
    "beta_2": 0.999,
    "epsilon": 1e-7
}

# Loss function
LOSS_FUNCTION = "categorical_crossentropy"  # Para multi-clase one-hot
# LOSS_FUNCTION = "sparse_categorical_crossentropy"  # Para multi-clase con índices

# Métricas
METRICS = ["accuracy", "top_2_accuracy", "precision", "recall"]

# ============================================
# CALLBACKS Y ESTRATEGIAS
# ============================================

# Early Stopping
USE_EARLY_STOPPING = True
EARLY_STOPPING_PATIENCE = 10     # Épocas sin mejora
EARLY_STOPPING_MONITOR = "val_loss"
EARLY_STOPPING_MODE = "min"      # min para loss, max para accuracy
EARLY_STOPPING_MIN_DELTA = 0.001

# Model Checkpoint
USE_MODEL_CHECKPOINT = True
CHECKPOINT_MONITOR = "val_accuracy"
CHECKPOINT_MODE = "max"
CHECKPOINT_SAVE_BEST_ONLY = True
CHECKPOINT_SAVE_WEIGHTS_ONLY = False

# Reduce Learning Rate on Plateau
USE_REDUCE_LR = True
REDUCE_LR_FACTOR = 0.5           # Reducir LR a la mitad
REDUCE_LR_PATIENCE = 5           # Épocas sin mejora
REDUCE_LR_MIN_LR = MIN_LEARNING_RATE
REDUCE_LR_MONITOR = "val_loss"

# TensorBoard
USE_TENSORBOARD = True
TENSORBOARD_UPDATE_FREQ = "epoch"  # epoch o batch
TENSORBOARD_HISTOGRAM_FREQ = 1
TENSORBOARD_WRITE_GRAPH = True
TENSORBOARD_WRITE_IMAGES = True

# CSV Logger
USE_CSV_LOGGER = True

# Custom Callbacks
USE_LEARNING_RATE_SCHEDULE = False  # Usar schedule personalizado

# ============================================
# DIVISIÓN DEL DATASET
# ============================================

# Split train/validation
TRAIN_SPLIT = 0.8                # 80% entrenamiento
VALIDATION_SPLIT = 0.2           # 20% validación

# Tamaño mínimo del dataset por clase
MIN_IMAGES_PER_CLASS = 100

# ============================================
# EVALUACIÓN
# ============================================

# Métricas de evaluación
EVALUATION_METRICS = [
    "accuracy",
    "precision",
    "recall",
    "f1_score",
    "confusion_matrix",
    "classification_report"
]

# Visualización
PLOT_TRAINING_HISTORY = True
PLOT_CONFUSION_MATRIX = True
PLOT_ROC_CURVE = True
SAVE_PREDICTIONS = True

# ============================================
# EXPORTACIÓN DEL MODELO
# ============================================

# Formatos de exportación
SAVE_H5_FORMAT = True            # Keras .h5
SAVE_TFLITE_FORMAT = True        # TensorFlow Lite (móvil)
SAVE_SAVEDMODEL_FORMAT = False   # TensorFlow SavedModel
SAVE_ONNX_FORMAT = False         # ONNX (interoperabilidad)

# TFLite optimizaciones
TFLITE_OPTIMIZE = True
TFLITE_OPTIMIZATION_TYPE = "DEFAULT"  # DEFAULT, FLOAT16, INT8

# Nombres de archivos
MODEL_H5_NAME = "clothing_classifier.h5"
MODEL_TFLITE_NAME = "clothing_classifier.tflite"
MODEL_METADATA_NAME = "model_metadata.json"

# ============================================
# REPRODUCIBILIDAD
# ============================================

# Semilla aleatoria para reproducibilidad
RANDOM_SEED = 42

# ============================================
# HARDWARE Y RENDIMIENTO
# ============================================

# GPU
USE_GPU = True
GPU_MEMORY_GROWTH = True         # Asignar memoria progresivamente
MIXED_PRECISION = False          # Mixed precision training (RTX GPUs)

# Multi-GPU
USE_MULTI_GPU = False
NUM_GPUS = 1

# Parallel processing
NUM_WORKERS = 4                  # Workers para data loading
USE_MULTIPROCESSING = True

# ============================================
# LOGGING
# ============================================

# Nivel de logging
LOG_LEVEL = "INFO"               # DEBUG, INFO, WARNING, ERROR

# Formato de logs
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Archivo de log
TRAINING_LOG_FILE = LOGS_DIR / "training.log"

# ============================================
# CONFIGURACIÓN DE DEFECT DETECTION (opcional)
# ============================================

# Si se integra con DefectDetect
USE_DEFECT_DETECTION = False
DEFECT_CONFIDENCE_THRESHOLD = 0.7
FILTER_DEFECTIVE_IMAGES = False

# ============================================
# FUNCIONES AUXILIARES
# ============================================

def get_model_path(model_name=None):
    """Obtener ruta completa del modelo"""
    if model_name is None:
        model_name = MODEL_H5_NAME
    return TRAINED_MODEL_DIR / model_name

def get_tensorboard_dir(run_name=None):
    """Obtener directorio de TensorBoard para un run específico"""
    if run_name is None:
        from datetime import datetime
        run_name = datetime.now().strftime("%Y%m%d-%H%M%S")
    return TENSORBOARD_DIR / run_name

def get_class_weights(class_counts=None):
    """
    Calcular pesos de clases para balanceo
    
    Args:
        class_counts: Dict con conteo de imágenes por clase
        
    Returns:
        Dict con pesos por clase
    """
    if class_counts is None:
        return None
    
    total = sum(class_counts.values())
    num_classes = len(class_counts)
    
    class_weights = {}
    for class_name, count in class_counts.items():
        class_idx = CLASS_TO_IDX[class_name]
        weight = total / (num_classes * count)
        class_weights[class_idx] = weight
    
    return class_weights

def print_config():
    """Imprimir configuración actual"""
    print("\n" + "="*60)
    print("CLOTHING AI CLASSIFIER - CONFIGURACIÓN")
    print("="*60)
    print(f"Arquitectura: {MODEL_ARCHITECTURE}")
    print(f"Clases: {NUM_CLASSES} - {CLASS_NAMES}")
    print(f"Tamaño de imagen: {IMAGE_SIZE}")
    print(f"Batch size: {BATCH_SIZE}")
    print(f"Épocas: {EPOCHS}")
    print(f"Learning rate inicial: {INITIAL_LEARNING_RATE}")
    print(f"Optimizador: {OPTIMIZER}")
    print(f"Transfer learning: {USE_PRETRAINED}")
    print(f"GPU: {USE_GPU}")
    print(f"Dataset train: {TRAIN_DIR}")
    print(f"Dataset validation: {VALIDATION_DIR}")
    print(f"Modelo guardado en: {TRAINED_MODEL_DIR}")
    print("="*60 + "\n")

# ============================================
# VALIDACIÓN DE CONFIGURACIÓN
# ============================================

def validate_config():
    """Validar que la configuración es correcta"""
    errors = []
    
    # Verificar directorios
    if not TRAIN_DIR.exists():
        errors.append(f"Directorio de train no existe: {TRAIN_DIR}")
    
    if not VALIDATION_DIR.exists():
        errors.append(f"Directorio de validation no existe: {VALIDATION_DIR}")
    
    # Verificar clases
    if TRAIN_DIR.exists():
        train_classes = [d.name for d in TRAIN_DIR.iterdir() if d.is_dir()]
        missing_classes = set(CLASS_NAMES) - set(train_classes)
        if missing_classes:
            errors.append(f"Clases faltantes en train: {missing_classes}")
    
    # Verificar hiperparámetros
    if BATCH_SIZE <= 0:
        errors.append("BATCH_SIZE debe ser positivo")
    
    if EPOCHS <= 0:
        errors.append("EPOCHS debe ser positivo")
    
    if INITIAL_LEARNING_RATE <= 0:
        errors.append("INITIAL_LEARNING_RATE debe ser positivo")
    
    if errors:
        print("\n⚠️  ERRORES DE CONFIGURACIÓN:")
        for error in errors:
            print(f"  - {error}")
        return False
    
    return True

if __name__ == "__main__":
    print_config()
    if validate_config():
        print("✅ Configuración válida")
    else:
        print("❌ Configuración inválida")
