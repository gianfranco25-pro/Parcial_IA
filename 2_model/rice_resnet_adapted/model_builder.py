"""
Clothing AI Classifier - Model Builder
=======================================
Construcción del modelo ResNet adaptado para clasificación de prendas
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.applications import (
    ResNet50, ResNet101, ResNet152,
    EfficientNetB0, MobileNetV2
)
import logging

from config import (
    MODEL_ARCHITECTURE, NUM_CLASSES,
    IMAGE_HEIGHT, IMAGE_WIDTH, IMAGE_CHANNELS,
    USE_PRETRAINED, FREEZE_BASE_LAYERS, UNFREEZE_FROM_LAYER,
    DENSE_UNITS, DROPOUT_RATE, USE_BATCH_NORM,
    ACTIVATION, FINAL_ACTIVATION,
    CLASS_NAMES
)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ClothingClassifierBuilder:
    """
    Constructor del modelo de clasificación de prendas
    """
    
    def __init__(self, architecture=MODEL_ARCHITECTURE, num_classes=NUM_CLASSES,
                 input_shape=(IMAGE_HEIGHT, IMAGE_WIDTH, IMAGE_CHANNELS),
                 pretrained=USE_PRETRAINED):
        """
        Args:
            architecture: Nombre de la arquitectura (ResNet50, ResNet101, etc.)
            num_classes: Número de clases a clasificar
            input_shape: Forma de la entrada (height, width, channels)
            pretrained: Usar pesos pre-entrenados de ImageNet
        """
        self.architecture = architecture
        self.num_classes = num_classes
        self.input_shape = input_shape
        self.pretrained = pretrained
        self.model = None
        
        logger.info(f"Inicializando ModelBuilder")
        logger.info(f"  Arquitectura: {architecture}")
        logger.info(f"  Clases: {num_classes}")
        logger.info(f"  Input shape: {input_shape}")
        logger.info(f"  Pre-trained: {pretrained}")
    
    def build_model(self, freeze_base=FREEZE_BASE_LAYERS):
        """
        Construir el modelo completo con transfer learning
        
        Args:
            freeze_base: Si congelar las capas base
            
        Returns:
            Modelo compilado
        """
        logger.info("🔨 Construyendo modelo...")
        
        # Crear modelo base
        base_model = self._create_base_model()
        
        # Congelar capas base si es necesario
        if freeze_base:
            base_model.trainable = False
            logger.info(f"  ❄️  Capas base congeladas")
        else:
            logger.info(f"  🔥 Capas base entrenables")
        
        # Construir el modelo completo
        inputs = keras.Input(shape=self.input_shape, name='input_layer')
        
        # Pre-procesamiento (si es necesario)
        x = inputs
        
        # Pasar por el modelo base
        x = base_model(x, training=not freeze_base)
        
        # Global Average Pooling
        x = layers.GlobalAveragePooling2D(name='global_avg_pool')(x)
        
        # Capas densas personalizadas
        x = self._add_custom_layers(x)
        
        # Capa de salida
        outputs = layers.Dense(
            self.num_classes,
            activation=FINAL_ACTIVATION,
            name='output_layer'
        )(x)
        
        # Crear modelo
        self.model = keras.Model(inputs=inputs, outputs=outputs, name='clothing_classifier')
        
        logger.info(f"✅ Modelo construido exitosamente")
        logger.info(f"  Total params: {self.model.count_params():,}")
        
        return self.model
    
    def _create_base_model(self):
        """Crear el modelo base según la arquitectura especificada"""
        
        weights = 'imagenet' if self.pretrained else None
        
        # Seleccionar arquitectura
        if self.architecture == "ResNet50":
            base_model = ResNet50(
                include_top=False,
                weights=weights,
                input_shape=self.input_shape
            )
        elif self.architecture == "ResNet101":
            base_model = ResNet101(
                include_top=False,
                weights=weights,
                input_shape=self.input_shape
            )
        elif self.architecture == "ResNet152":
            base_model = ResNet152(
                include_top=False,
                weights=weights,
                input_shape=self.input_shape
            )
        elif self.architecture == "EfficientNetB0":
            base_model = EfficientNetB0(
                include_top=False,
                weights=weights,
                input_shape=self.input_shape
            )
        elif self.architecture == "MobileNetV2":
            base_model = MobileNetV2(
                include_top=False,
                weights=weights,
                input_shape=self.input_shape
            )
        else:
            raise ValueError(f"Arquitectura no soportada: {self.architecture}")
        
        logger.info(f"  ✅ Modelo base {self.architecture} creado")
        logger.info(f"     Capas: {len(base_model.layers)}")
        
        return base_model
    
    def _add_custom_layers(self, x):
        """
        Agregar capas densas personalizadas
        
        Args:
            x: Tensor de entrada
            
        Returns:
            Tensor de salida
        """
        # Capas densas con configuración personalizada
        for i, units in enumerate(DENSE_UNITS):
            # Batch Normalization
            if USE_BATCH_NORM:
                x = layers.BatchNormalization(name=f'batch_norm_{i+1}')(x)
            
            # Dense layer
            x = layers.Dense(
                units,
                activation=ACTIVATION,
                kernel_regularizer=keras.regularizers.l2(0.01),
                name=f'dense_{i+1}'
            )(x)
            
            # Dropout
            if DROPOUT_RATE > 0:
                x = layers.Dropout(DROPOUT_RATE, name=f'dropout_{i+1}')(x)
        
        return x
    
    def unfreeze_base_layers(self, from_layer=UNFREEZE_FROM_LAYER):
        """
        Descongelar capas base para fine-tuning
        
        Args:
            from_layer: Índice de la capa desde donde descongelar
        """
        if self.model is None:
            raise ValueError("Primero construye el modelo con build_model()")
        
        # Obtener el modelo base (primer layer que no es Input)
        base_model = self.model.layers[1]
        
        # Descongelar desde la capa especificada
        base_model.trainable = True
        
        for layer in base_model.layers[:from_layer]:
            layer.trainable = False
        
        trainable_count = sum([1 for layer in base_model.layers if layer.trainable])
        
        logger.info(f"🔥 Fine-tuning activado:")
        logger.info(f"   Capas entrenables: {trainable_count}/{len(base_model.layers)}")
        logger.info(f"   Desde capa: {from_layer}")
    
    def get_model_summary(self):
        """Obtener resumen del modelo"""
        if self.model is None:
            raise ValueError("Primero construye el modelo con build_model()")
        
        return self.model.summary()
    
    def save_model_architecture(self, filepath='model_architecture.json'):
        """Guardar arquitectura del modelo en JSON"""
        if self.model is None:
            raise ValueError("Primero construye el modelo con build_model()")
        
        with open(filepath, 'w') as f:
            f.write(self.model.to_json())
        
        logger.info(f"✅ Arquitectura guardada en: {filepath}")
    
    def plot_model(self, filepath='model_architecture.png'):
        """Visualizar arquitectura del modelo"""
        if self.model is None:
            raise ValueError("Primero construye el modelo con build_model()")
        
        try:
            keras.utils.plot_model(
                self.model,
                to_file=filepath,
                show_shapes=True,
                show_layer_names=True,
                rankdir='TB',
                expand_nested=True,
                dpi=150
            )
            logger.info(f"✅ Diagrama guardado en: {filepath}")
        except Exception as e:
            logger.warning(f"⚠️  No se pudo crear el diagrama: {e}")


def build_resnet_custom(num_classes=NUM_CLASSES, 
                       input_shape=(IMAGE_HEIGHT, IMAGE_WIDTH, IMAGE_CHANNELS)):
    """
    Construir un ResNet personalizado desde cero (sin transfer learning)
    Útil si no se quiere usar pesos pre-entrenados
    
    Args:
        num_classes: Número de clases
        input_shape: Forma de la entrada
        
    Returns:
        Modelo Keras
    """
    
    def residual_block(x, filters, kernel_size=3, stride=1, conv_shortcut=False, name=None):
        """Bloque residual de ResNet"""
        if conv_shortcut:
            shortcut = layers.Conv2D(
                filters, 1, strides=stride, name=name + '_0_conv'
            )(x)
            shortcut = layers.BatchNormalization(name=name + '_0_bn')(shortcut)
        else:
            shortcut = x
        
        x = layers.Conv2D(filters, kernel_size, strides=stride, padding='same', name=name + '_1_conv')(x)
        x = layers.BatchNormalization(name=name + '_1_bn')(x)
        x = layers.Activation('relu', name=name + '_1_relu')(x)
        
        x = layers.Conv2D(filters, kernel_size, padding='same', name=name + '_2_conv')(x)
        x = layers.BatchNormalization(name=name + '_2_bn')(x)
        
        x = layers.Add(name=name + '_add')([shortcut, x])
        x = layers.Activation('relu', name=name + '_out')(x)
        
        return x
    
    inputs = keras.Input(shape=input_shape)
    
    # Initial conv
    x = layers.Conv2D(64, 7, strides=2, padding='same', name='conv1')(inputs)
    x = layers.BatchNormalization(name='bn1')(x)
    x = layers.Activation('relu', name='relu1')(x)
    x = layers.MaxPooling2D(3, strides=2, padding='same', name='pool1')(x)
    
    # Residual blocks
    x = residual_block(x, 64, conv_shortcut=True, name='block1_unit1')
    x = residual_block(x, 64, name='block1_unit2')
    
    x = residual_block(x, 128, stride=2, conv_shortcut=True, name='block2_unit1')
    x = residual_block(x, 128, name='block2_unit2')
    
    x = residual_block(x, 256, stride=2, conv_shortcut=True, name='block3_unit1')
    x = residual_block(x, 256, name='block3_unit2')
    
    x = residual_block(x, 512, stride=2, conv_shortcut=True, name='block4_unit1')
    x = residual_block(x, 512, name='block4_unit2')
    
    # Top
    x = layers.GlobalAveragePooling2D(name='avg_pool')(x)
    x = layers.Dense(num_classes, activation='softmax', name='predictions')(x)
    
    model = keras.Model(inputs, x, name='resnet_custom')
    
    return model


def create_ensemble_model(models_list, num_classes=NUM_CLASSES):
    """
    Crear un modelo ensemble combinando múltiples modelos
    
    Args:
        models_list: Lista de modelos pre-entrenados
        num_classes: Número de clases
        
    Returns:
        Modelo ensemble
    """
    # Inputs
    inputs = keras.Input(shape=(IMAGE_HEIGHT, IMAGE_WIDTH, IMAGE_CHANNELS))
    
    # Obtener predicciones de cada modelo
    outputs = [model(inputs) for model in models_list]
    
    # Promediar predicciones
    avg_output = layers.Average()(outputs)
    
    # Crear modelo
    ensemble = keras.Model(inputs=inputs, outputs=avg_output, name='ensemble_model')
    
    logger.info(f"✅ Modelo ensemble creado con {len(models_list)} modelos")
    
    return ensemble


def load_pretrained_model(model_path):
    """
    Cargar un modelo pre-entrenado
    
    Args:
        model_path: Ruta al archivo del modelo (.h5)
        
    Returns:
        Modelo cargado
    """
    try:
        model = keras.models.load_model(model_path)
        logger.info(f"✅ Modelo cargado desde: {model_path}")
        return model
    except Exception as e:
        logger.error(f"❌ Error al cargar modelo: {e}")
        return None


if __name__ == "__main__":
    """
    Prueba del model builder
    """
    print("\n" + "="*60)
    print("TESTING MODEL BUILDER")
    print("="*60)
    
    # Crear builder
    print("\n1. Creando model builder...")
    builder = ClothingClassifierBuilder()
    
    # Construir modelo
    print("\n2. Construyendo modelo ResNet50...")
    model = builder.build_model()
    
    # Mostrar resumen
    print("\n3. Resumen del modelo:")
    model.summary()
    
    # Información de capas
    print("\n4. Información de capas:")
    print(f"  Total de capas: {len(model.layers)}")
    print(f"  Total de parámetros: {model.count_params():,}")
    
    trainable_params = sum([tf.size(w).numpy() for w in model.trainable_weights])
    non_trainable_params = sum([tf.size(w).numpy() for w in model.non_trainable_weights])
    
    print(f"  Parámetros entrenables: {trainable_params:,}")
    print(f"  Parámetros no entrenables: {non_trainable_params:,}")
    
    # Guardar arquitectura
    print("\n5. Guardando arquitectura...")
    builder.save_model_architecture('test_architecture.json')
    
    # Intentar crear diagrama
    print("\n6. Creando diagrama del modelo...")
    builder.plot_model('test_model.png')
    
    print("\n✅ Model builder funcionando correctamente")
