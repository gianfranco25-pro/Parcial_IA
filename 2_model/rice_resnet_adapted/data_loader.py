"""
Clothing AI Classifier - Data Loader
=====================================
Cargador de datos con data augmentation para entrenamiento y validación
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from pathlib import Path
import json
import logging

from config import (
    TRAIN_DIR, VALIDATION_DIR,
    IMAGE_SIZE, IMAGE_HEIGHT, IMAGE_WIDTH,
    BATCH_SIZE, CLASS_NAMES, NUM_CLASSES,
    TRAIN_AUGMENTATION, VALIDATION_AUGMENTATION,
    IMAGENET_MEAN, IMAGENET_STD,
    RANDOM_SEED, CLASS_TO_IDX
)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ClothingDataLoader:
    """
    Cargador de datos para el dataset de ropa
    """
    
    def __init__(self, train_dir=None, val_dir=None, batch_size=BATCH_SIZE,
                 image_size=IMAGE_SIZE, augment=True, seed=RANDOM_SEED):
        """
        Args:
            train_dir: Directorio de entrenamiento
            val_dir: Directorio de validación
            batch_size: Tamaño del batch
            image_size: Tamaño de las imágenes (height, width)
            augment: Aplicar data augmentation
            seed: Semilla aleatoria
        """
        self.train_dir = Path(train_dir) if train_dir else TRAIN_DIR
        self.val_dir = Path(val_dir) if val_dir else VALIDATION_DIR
        self.batch_size = batch_size
        self.image_size = image_size
        self.augment = augment
        self.seed = seed
        
        self.train_generator = None
        self.val_generator = None
        self.class_weights = None
        self.dataset_info = {}
        
        logger.info(f"Inicializando DataLoader")
        logger.info(f"Train dir: {self.train_dir}")
        logger.info(f"Val dir: {self.val_dir}")
        
    def create_generators(self):
        """Crear generadores de datos para train y validation"""
        
        # Generador de entrenamiento con augmentation
        if self.augment:
            train_datagen = ImageDataGenerator(
                rescale=1./255,
                rotation_range=TRAIN_AUGMENTATION["rotation_range"],
                width_shift_range=TRAIN_AUGMENTATION["width_shift_range"],
                height_shift_range=TRAIN_AUGMENTATION["height_shift_range"],
                shear_range=TRAIN_AUGMENTATION["shear_range"],
                zoom_range=TRAIN_AUGMENTATION["zoom_range"],
                horizontal_flip=TRAIN_AUGMENTATION["horizontal_flip"],
                vertical_flip=TRAIN_AUGMENTATION["vertical_flip"],
                brightness_range=TRAIN_AUGMENTATION["brightness_range"],
                fill_mode=TRAIN_AUGMENTATION["fill_mode"]
            )
            logger.info("✅ Data augmentation activado para entrenamiento")
        else:
            train_datagen = ImageDataGenerator(rescale=1./255)
            logger.info("⚠️  Data augmentation desactivado")
        
        # Generador de validación (solo rescale)
        val_datagen = ImageDataGenerator(rescale=1./255)
        
        # Crear generador de entrenamiento
        self.train_generator = train_datagen.flow_from_directory(
            self.train_dir,
            target_size=self.image_size,
            batch_size=self.batch_size,
            class_mode='categorical',  # One-hot encoding
            classes=CLASS_NAMES,
            shuffle=True,
            seed=self.seed
        )
        
        # Crear generador de validación
        self.val_generator = val_datagen.flow_from_directory(
            self.val_dir,
            target_size=self.image_size,
            batch_size=self.batch_size,
            class_mode='categorical',
            classes=CLASS_NAMES,
            shuffle=False  # NO shuffle en validación
        )
        
        logger.info(f"✅ Generadores creados:")
        logger.info(f"   Train samples: {self.train_generator.samples}")
        logger.info(f"   Val samples: {self.val_generator.samples}")
        logger.info(f"   Classes: {self.train_generator.class_indices}")
        
        return self.train_generator, self.val_generator
    
    def get_dataset_info(self):
        """Obtener información del dataset"""
        
        if not self.train_generator:
            self.create_generators()
        
        train_counts = self._count_images_per_class(self.train_dir)
        val_counts = self._count_images_per_class(self.val_dir)
        
        self.dataset_info = {
            "num_classes": NUM_CLASSES,
            "class_names": CLASS_NAMES,
            "train_samples": self.train_generator.samples,
            "val_samples": self.val_generator.samples,
            "train_counts": train_counts,
            "val_counts": val_counts,
            "image_size": self.image_size,
            "batch_size": self.batch_size,
            "class_indices": self.train_generator.class_indices
        }
        
        return self.dataset_info
    
    def _count_images_per_class(self, directory):
        """Contar imágenes por clase en un directorio"""
        counts = {}
        for class_name in CLASS_NAMES:
            class_dir = Path(directory) / class_name
            if class_dir.exists():
                image_files = list(class_dir.glob("*.jpg")) + \
                             list(class_dir.glob("*.jpeg")) + \
                             list(class_dir.glob("*.png"))
                counts[class_name] = len(image_files)
            else:
                counts[class_name] = 0
                logger.warning(f"⚠️  Directorio no encontrado: {class_dir}")
        
        return counts
    
    def calculate_class_weights(self):
        """
        Calcular pesos de clases para balanceo
        Útil cuando hay desbalance en el dataset
        """
        if not self.dataset_info:
            self.get_dataset_info()
        
        train_counts = self.dataset_info["train_counts"]
        total = sum(train_counts.values())
        
        class_weights = {}
        for class_name, count in train_counts.items():
            if count > 0:
                class_idx = CLASS_TO_IDX[class_name]
                weight = total / (NUM_CLASSES * count)
                class_weights[class_idx] = weight
        
        self.class_weights = class_weights
        
        logger.info("⚖️  Class weights calculados:")
        for idx, weight in class_weights.items():
            class_name = CLASS_NAMES[idx]
            logger.info(f"   {class_name}: {weight:.4f}")
        
        return class_weights
    
    def print_dataset_summary(self):
        """Imprimir resumen del dataset"""
        if not self.dataset_info:
            self.get_dataset_info()
        
        info = self.dataset_info
        
        print("\n" + "="*60)
        print("DATASET SUMMARY")
        print("="*60)
        print(f"Número de clases: {info['num_classes']}")
        print(f"Tamaño de imagen: {info['image_size']}")
        print(f"Batch size: {info['batch_size']}")
        print("\nTrain Dataset:")
        print(f"  Total samples: {info['train_samples']}")
        for class_name, count in info['train_counts'].items():
            pct = (count / info['train_samples'] * 100) if info['train_samples'] > 0 else 0
            print(f"    {class_name}: {count} ({pct:.1f}%)")
        
        print("\nValidation Dataset:")
        print(f"  Total samples: {info['val_samples']}")
        for class_name, count in info['val_counts'].items():
            pct = (count / info['val_samples'] * 100) if info['val_samples'] > 0 else 0
            print(f"    {class_name}: {count} ({pct:.1f}%)")
        
        # Verificar balanceo
        train_counts_list = list(info['train_counts'].values())
        if train_counts_list:
            imbalance_ratio = max(train_counts_list) / min(train_counts_list)
            print(f"\nImbalance ratio: {imbalance_ratio:.2f}")
            if imbalance_ratio > 2:
                print("⚠️  Dataset desbalanceado - considerar usar class_weights")
            else:
                print("✅ Dataset balanceado")
        
        print("="*60 + "\n")
    
    def save_dataset_info(self, output_path):
        """Guardar información del dataset en JSON"""
        if not self.dataset_info:
            self.get_dataset_info()
        
        with open(output_path, 'w') as f:
            json.dump(self.dataset_info, f, indent=4)
        
        logger.info(f"✅ Dataset info guardado en: {output_path}")


def create_tf_dataset(directory, batch_size=BATCH_SIZE, image_size=IMAGE_SIZE,
                     augment=True, shuffle=True, seed=RANDOM_SEED):
    """
    Crear tf.data.Dataset para mejor rendimiento
    Alternativa a ImageDataGenerator
    
    Args:
        directory: Directorio con las imágenes
        batch_size: Tamaño del batch
        image_size: Tamaño de las imágenes
        augment: Aplicar data augmentation
        shuffle: Mezclar datos
        seed: Semilla aleatoria
        
    Returns:
        tf.data.Dataset
    """
    
    # Cargar dataset desde directorio
    dataset = tf.keras.utils.image_dataset_from_directory(
        directory,
        labels='inferred',
        label_mode='categorical',
        class_names=CLASS_NAMES,
        batch_size=batch_size,
        image_size=image_size,
        shuffle=shuffle,
        seed=seed
    )
    
    # Normalización
    normalization_layer = tf.keras.layers.Rescaling(1./255)
    dataset = dataset.map(lambda x, y: (normalization_layer(x), y))
    
    # Data augmentation (solo para train)
    if augment:
        augmentation_layers = tf.keras.Sequential([
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomRotation(0.1),
            tf.keras.layers.RandomZoom(0.2),
            tf.keras.layers.RandomContrast(0.2),
        ])
        
        dataset = dataset.map(
            lambda x, y: (augmentation_layers(x, training=True), y),
            num_parallel_calls=tf.data.AUTOTUNE
        )
    
    # Optimizaciones de rendimiento
    dataset = dataset.cache()
    if shuffle:
        dataset = dataset.shuffle(buffer_size=1000, seed=seed)
    dataset = dataset.prefetch(buffer_size=tf.data.AUTOTUNE)
    
    return dataset


def preprocess_image(image_path, target_size=IMAGE_SIZE):
    """
    Preprocesar una imagen individual para predicción
    
    Args:
        image_path: Ruta de la imagen
        target_size: Tamaño objetivo
        
    Returns:
        Imagen preprocesada como array numpy
    """
    from tensorflow.keras.preprocessing import image
    
    # Cargar imagen
    img = image.load_img(image_path, target_size=target_size)
    
    # Convertir a array
    img_array = image.img_to_array(img)
    
    # Normalizar
    img_array = img_array / 255.0
    
    # Expandir dimensión del batch
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array


def visualize_augmentation(data_loader, num_examples=5):
    """
    Visualizar ejemplos de data augmentation
    
    Args:
        data_loader: Instancia de ClothingDataLoader
        num_examples: Número de ejemplos a mostrar
    """
    import matplotlib.pyplot as plt
    
    if not data_loader.train_generator:
        data_loader.create_generators()
    
    # Obtener un batch
    images, labels = next(data_loader.train_generator)
    
    # Crear figura
    fig, axes = plt.subplots(2, num_examples, figsize=(15, 6))
    fig.suptitle('Data Augmentation Examples', fontsize=16)
    
    for i in range(min(num_examples, len(images))):
        # Imagen original (primera fila)
        axes[0, i].imshow(images[i])
        class_idx = np.argmax(labels[i])
        class_name = CLASS_NAMES[class_idx]
        axes[0, i].set_title(f"{class_name}")
        axes[0, i].axis('off')
        
        # Imagen aumentada (segunda fila)
        augmented_img, _ = next(data_loader.train_generator)
        axes[1, i].imshow(augmented_img[0])
        axes[1, i].set_title("Augmented")
        axes[1, i].axis('off')
    
    plt.tight_layout()
    plt.savefig('augmentation_examples.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    logger.info("✅ Ejemplos de augmentation guardados en: augmentation_examples.png")


def verify_dataset_structure(base_dir):
    """
    Verificar que la estructura del dataset sea correcta
    
    Args:
        base_dir: Directorio base (train o validation)
        
    Returns:
        bool: True si la estructura es válida
    """
    base_path = Path(base_dir)
    
    if not base_path.exists():
        logger.error(f"❌ Directorio no existe: {base_dir}")
        return False
    
    valid = True
    for class_name in CLASS_NAMES:
        class_dir = base_path / class_name
        
        if not class_dir.exists():
            logger.error(f"❌ Falta directorio de clase: {class_dir}")
            valid = False
            continue
        
        # Contar imágenes
        image_files = list(class_dir.glob("*.jpg")) + \
                     list(class_dir.glob("*.jpeg")) + \
                     list(class_dir.glob("*.png"))
        
        if len(image_files) == 0:
            logger.warning(f"⚠️  Clase {class_name} no tiene imágenes")
            valid = False
        else:
            logger.info(f"✅ {class_name}: {len(image_files)} imágenes")
    
    return valid


if __name__ == "__main__":
    """
    Prueba del data loader
    """
    print("\n" + "="*60)
    print("TESTING DATA LOADER")
    print("="*60)
    
    # Verificar estructura
    print("\n1. Verificando estructura del dataset...")
    train_valid = verify_dataset_structure(TRAIN_DIR)
    val_valid = verify_dataset_structure(VALIDATION_DIR)
    
    if train_valid and val_valid:
        # Crear data loader
        print("\n2. Creando data loader...")
        loader = ClothingDataLoader()
        
        # Crear generadores
        print("\n3. Creando generadores...")
        train_gen, val_gen = loader.create_generators()
        
        # Mostrar resumen
        print("\n4. Resumen del dataset:")
        loader.print_dataset_summary()
        
        # Calcular class weights
        print("\n5. Calculando class weights...")
        class_weights = loader.calculate_class_weights()
        
        # Guardar información
        print("\n6. Guardando información del dataset...")
        loader.save_dataset_info("dataset_info.json")
        
        print("\n✅ Data loader funcionando correctamente")
    else:
        print("\n❌ Error en la estructura del dataset")
