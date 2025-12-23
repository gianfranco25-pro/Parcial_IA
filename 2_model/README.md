# 🤖 Modelo de IA - Clothing Classifier

Sistema de clasificación de prendas basado en ResNet con Transfer Learning adaptado para 4 clases.

## 📁 Estructura

```
2_model/
├── rice_resnet_adapted/          # Código del modelo
│   ├── config.py                 # ⭐ Configuración central
│   ├── data_loader.py            # Carga y augmentation de datos
│   ├── model_builder.py          # Construcción del modelo ResNet
│   ├── train.py                  # Lógica de entrenamiento
│   ├── evaluate.py               # Evaluación y métricas
│   ├── main.py                   # ⭐ Script principal
│   └── requirements.txt          # Dependencias
│
├── trained_model/                # Modelos entrenados
│   ├── clothing_classifier.h5    # Modelo final
│   ├── clothing_classifier.tflite # Versión móvil
│   └── model_metadata.json       # Metadatos
│
├── logs/                         # Logs de entrenamiento
│   ├── tensorboard/              # Logs de TensorBoard
│   └── training_history.json     # Historial
│
└── notebooks/                    # Análisis exploratorio
    ├── EDA.ipynb                 # Análisis del dataset
    └── model_evaluation.ipynb    # Evaluación detallada
```

## 🚀 Instalación

```bash
# 1. Crear entorno virtual
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 2. Instalar dependencias
cd 2_model/rice_resnet_adapted
pip install -r requirements.txt
```

## 📊 Clases del Modelo

| Clase | Nombre Display | Descripción |
|-------|---------------|-------------|
| `polera_unisex` | Polera Unisex | Poleras de algodón unisex |
| `buzo_mujer_jogger` | Buzo Mujer Jogger | Buzos deportivos para mujer |
| `buzo_varon` | Buzo Varón | Buzos casuales para hombre |
| `buzo_mujer_palazzo` | Buzo Mujer Palazzo | Buzos elegantes para mujer |

## 🎯 Uso Básico

### 1. Entrenar el Modelo

```bash
python main.py train \
    --epochs 50 \
    --batch-size 32 \
    --learning-rate 0.001 \
    --architecture ResNet50 \
    --pretrained \
    --freeze-base \
    --augment \
    --use-class-weights
```

**Con fine-tuning:**

```bash
python main.py train \
    --epochs 50 \
    --fine-tune \
    --fine-tune-epochs 10 \
    --unfreeze-from 100
```

### 2. Evaluar el Modelo

```bash
python main.py evaluate \
    --model-path ../trained_model/clothing_classifier.h5 \
    --batch-size 32
```

### 3. Predecir una Imagen

```bash
python main.py predict \
    --model-path ../trained_model/clothing_classifier.h5 \
    --image-path ../../1_dataset/test_image.jpg
```

### 4. Exportar el Modelo

```bash
# TensorFlow Lite (móvil)
python main.py export \
    --model-path ../trained_model/clothing_classifier.h5 \
    --format tflite \
    --optimize

# SavedModel (producción)
python main.py export \
    --model-path ../trained_model/clothing_classifier.h5 \
    --format saved_model
```

## ⚙️ Configuración

Editar `config.py` para ajustar:

### Hiperparámetros

```python
BATCH_SIZE = 32
EPOCHS = 50
INITIAL_LEARNING_RATE = 0.001
OPTIMIZER = "adam"
```

### Arquitectura

```python
MODEL_ARCHITECTURE = "ResNet50"  # ResNet50, ResNet101, EfficientNetB0
DENSE_UNITS = [512, 256]
DROPOUT_RATE = 0.5
USE_BATCH_NORM = True
```

### Data Augmentation

```python
TRAIN_AUGMENTATION = {
    "rotation_range": 20,
    "width_shift_range": 0.2,
    "height_shift_range": 0.2,
    "zoom_range": 0.2,
    "horizontal_flip": True
}
```

### Callbacks

```python
USE_EARLY_STOPPING = True
EARLY_STOPPING_PATIENCE = 10

USE_MODEL_CHECKPOINT = True
USE_REDUCE_LR = True
USE_TENSORBOARD = True
```

## 📈 Monitoreo con TensorBoard

```bash
# En otra terminal, ejecutar:
tensorboard --logdir=../logs/tensorboard

# Abrir en navegador:
# http://localhost:6006
```

## 🎓 Flujo de Entrenamiento

```python
from config import *
from data_loader import ClothingDataLoader
from model_builder import ClothingClassifierBuilder
from train import ClothingTrainer
from evaluate import ClothingEvaluator

# 1. Cargar datos
loader = ClothingDataLoader()
train_gen, val_gen = loader.create_generators()
loader.print_dataset_summary()

# 2. Construir modelo
builder = ClothingClassifierBuilder()
model = builder.build_model()

# 3. Entrenar
trainer = ClothingTrainer(model, train_gen, val_gen)
trainer.compile_model()
history = trainer.train(epochs=50)
trainer.save_final_model()

# 4. Evaluar
evaluator = ClothingEvaluator(model, val_gen)
metrics = evaluator.full_evaluation()
```

## 📊 Métricas de Evaluación

El modelo genera:

- ✅ **Accuracy, Precision, Recall, F1-Score**
- ✅ **Matriz de Confusión** (normalizada y raw)
- ✅ **Curvas ROC** por clase
- ✅ **Distribución de confianza** en predicciones
- ✅ **Classification Report** detallado

Archivos generados en `logs/`:
- `confusion_matrix_normalized.png`
- `roc_curves.png`
- `prediction_confidence.png`
- `classification_report.txt`
- `evaluation_metrics.json`

## 🏗️ Arquitectura del Modelo

```
Input (224x224x3)
    ↓
ResNet50 Base (pre-trained ImageNet)
    ↓
GlobalAveragePooling2D
    ↓
BatchNormalization
    ↓
Dense(512) + ReLU + Dropout(0.5)
    ↓
BatchNormalization
    ↓
Dense(256) + ReLU + Dropout(0.5)
    ↓
Dense(4) + Softmax
    ↓
Output (4 classes)
```

## 🎯 Transfer Learning

1. **Fase 1: Freeze Base**
   - Congelar capas de ResNet50
   - Entrenar solo capas superiores
   - ~30-40 épocas

2. **Fase 2: Fine-tuning** (opcional)
   - Descongelar últimas capas de ResNet
   - Entrenar con learning rate bajo
   - ~10-20 épocas adicionales

## 📝 Tips de Entrenamiento

### Dataset Mínimo Recomendado
- **Por clase:** 100+ imágenes
- **Total:** 400+ imágenes
- **Split:** 80% train, 20% validation

### Buenas Prácticas

1. **Data Augmentation obligatorio** para datasets pequeños
2. **Class Weights** si hay desbalanceo > 2:1
3. **Early Stopping** para evitar overfitting
4. **ReduceLROnPlateau** para ajuste automático del learning rate
5. **TensorBoard** para monitoreo en tiempo real

### Problemas Comunes

| Problema | Solución |
|----------|----------|
| Overfitting | Aumentar dropout, más augmentation, regularización L2 |
| Underfitting | Más épocas, learning rate mayor, descongelar más capas |
| Convergencia lenta | Ajustar learning rate, verificar normalization |
| GPU out of memory | Reducir batch_size, usar mixed precision |

## 🔧 Troubleshooting

### Error: "No se encuentra el dataset"

```bash
# Verificar estructura:
python data_loader.py
```

### Error: GPU no detectada

```python
import tensorflow as tf
print(tf.config.list_physical_devices('GPU'))
```

### Instalar CUDA (NVIDIA GPU)

```bash
# Verificar versión de CUDA requerida
python -c "import tensorflow as tf; print(tf.version.VERSION)"

# Instalar TensorFlow-GPU
pip install tensorflow-gpu==2.15.0
```

## 📦 Exportación del Modelo

### TensorFlow Lite (Móvil/Edge)

```python
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
tflite_model = converter.convert()

with open('model.tflite', 'wb') as f:
    f.write(tflite_model)
```

### ONNX (Interoperabilidad)

```bash
pip install tf2onnx

python -m tf2onnx.convert \
    --keras model.h5 \
    --output model.onnx \
    --opset 13
```

## 🧪 Testing

```bash
# Ejecutar tests
pytest tests/

# Con coverage
pytest --cov=. tests/
```

## 📊 Resultados Esperados

Con un dataset balanceado de ~400 imágenes:

| Métrica | Esperado |
|---------|----------|
| Accuracy | > 90% |
| Macro F1-Score | > 0.88 |
| Mean ROC-AUC | > 0.95 |
| Training Time | ~30-60 min (GPU) |

## 🔗 Referencias

- **ResNet Paper:** [Deep Residual Learning](https://arxiv.org/abs/1512.03385)
- **Transfer Learning:** [TensorFlow Guide](https://www.tensorflow.org/tutorials/images/transfer_learning)
- **Data Augmentation:** [Keras ImageDataGenerator](https://keras.io/api/preprocessing/image/)

## 📞 Soporte

Para problemas con el modelo:
1. Verificar `config.py` - configuración correcta
2. Revisar logs en `logs/training.log`
3. Ejecutar `python main.py --help`

---

**Versión:** 1.0  
**Última actualización:** Diciembre 2024
