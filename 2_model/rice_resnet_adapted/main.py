"""
Clothing AI Classifier - Main Script
=====================================
Script principal para entrenar y evaluar el modelo
"""

import os
import sys
import argparse
import logging
from pathlib import Path

# Agregar directorio actual al path
sys.path.append(str(Path(__file__).parent))

import tensorflow as tf
import numpy as np

# Importar módulos del proyecto
from config import (
    print_config, validate_config,
    EPOCHS, BATCH_SIZE, INITIAL_LEARNING_RATE,
    TRAINED_MODEL_DIR, MODEL_H5_NAME,
    TRAIN_DIR, VALIDATION_DIR,
    RANDOM_SEED
)
from data_loader import ClothingDataLoader, verify_dataset_structure
from model_builder import ClothingClassifierBuilder
from train import ClothingTrainer
from evaluate import ClothingEvaluator

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('training.log')
    ]
)
logger = logging.getLogger(__name__)


def set_seed(seed=RANDOM_SEED):
    """Configurar semilla para reproducibilidad"""
    np.random.seed(seed)
    tf.random.set_seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)
    logger.info(f"✅ Semilla configurada: {seed}")


def configure_gpu():
    """Configurar GPU para entrenamiento"""
    gpus = tf.config.list_physical_devices('GPU')
    
    if gpus:
        try:
            # Configurar crecimiento de memoria
            for gpu in gpus:
                tf.config.experimental.set_memory_growth(gpu, True)
            
            logger.info(f"✅ GPU disponible: {len(gpus)} dispositivo(s)")
            for gpu in gpus:
                logger.info(f"   {gpu.name}")
        except RuntimeError as e:
            logger.warning(f"⚠️  Error al configurar GPU: {e}")
    else:
        logger.info("⚠️  No se detectó GPU, usando CPU")


def train_model(args):
    """
    Entrenar el modelo
    
    Args:
        args: Argumentos de línea de comandos
    """
    logger.info("\n" + "="*70)
    logger.info("CLOTHING AI CLASSIFIER - ENTRENAMIENTO")
    logger.info("="*70)
    
    # Configuración
    set_seed()
    configure_gpu()
    print_config()
    
    if not validate_config():
        logger.error("❌ Configuración inválida. Abortando.")
        return
    
    # Verificar estructura del dataset
    logger.info("\n1. Verificando dataset...")
    if not verify_dataset_structure(args.train_dir):
        logger.error("❌ Estructura de train incorrecta")
        return
    
    if not verify_dataset_structure(args.val_dir):
        logger.error("❌ Estructura de validation incorrecta")
        return
    
    # Cargar datos
    logger.info("\n2. Cargando datos...")
    data_loader = ClothingDataLoader(
        train_dir=args.train_dir,
        val_dir=args.val_dir,
        batch_size=args.batch_size,
        augment=args.augment
    )
    
    train_gen, val_gen = data_loader.create_generators()
    data_loader.print_dataset_summary()
    
    # Calcular class weights si hay desbalanceo
    class_weights = None
    if args.use_class_weights:
        class_weights = data_loader.calculate_class_weights()
    
    # Construir modelo
    logger.info("\n3. Construyendo modelo...")
    model_builder = ClothingClassifierBuilder(
        architecture=args.architecture,
        pretrained=args.pretrained
    )
    
    model = model_builder.build_model(freeze_base=args.freeze_base)
    model.summary()
    
    # Entrenar
    logger.info("\n4. Iniciando entrenamiento...")
    trainer = ClothingTrainer(
        model=model,
        train_generator=train_gen,
        val_generator=val_gen,
        class_weights=class_weights
    )
    
    trainer.compile_model(learning_rate=args.learning_rate)
    history = trainer.train(epochs=args.epochs)
    
    # Guardar modelo
    logger.info("\n5. Guardando modelo...")
    trainer.save_final_model(args.model_name)
    trainer.plot_training_history()
    
    # Fine-tuning (opcional)
    if args.fine_tune and args.freeze_base:
        logger.info("\n6. Iniciando fine-tuning...")
        model_builder.unfreeze_base_layers(from_layer=args.unfreeze_from)
        
        trainer.compile_model(learning_rate=args.learning_rate / 10)
        trainer.train(
            epochs=args.epochs + args.fine_tune_epochs,
            initial_epoch=args.epochs
        )
        
        trainer.save_final_model(args.model_name.replace('.h5', '_finetuned.h5'))
    
    logger.info("\n✅ Entrenamiento completado exitosamente!")


def evaluate_model(args):
    """
    Evaluar el modelo
    
    Args:
        args: Argumentos de línea de comandos
    """
    logger.info("\n" + "="*70)
    logger.info("CLOTHING AI CLASSIFIER - EVALUACIÓN")
    logger.info("="*70)
    
    # Verificar que existe el modelo
    model_path = Path(args.model_path)
    if not model_path.exists():
        logger.error(f"❌ Modelo no encontrado: {model_path}")
        return
    
    # Cargar datos de prueba
    logger.info("\n1. Cargando datos de prueba...")
    data_loader = ClothingDataLoader(
        train_dir=args.val_dir,  # Usar validation como test
        val_dir=args.val_dir,
        batch_size=args.batch_size,
        augment=False  # Sin augmentation para evaluación
    )
    
    _, test_gen = data_loader.create_generators()
    
    # Evaluar
    logger.info("\n2. Evaluando modelo...")
    evaluator = ClothingEvaluator(model_path, test_gen)
    metrics = evaluator.full_evaluation()
    
    # Mostrar resumen
    logger.info("\n" + "="*70)
    logger.info("RESUMEN DE EVALUACIÓN")
    logger.info("="*70)
    logger.info(f"Accuracy: {metrics['overall']['accuracy']:.4f}")
    logger.info(f"Macro F1-Score: {metrics['overall']['macro_f1']:.4f}")
    logger.info(f"Weighted F1-Score: {metrics['overall']['weighted_f1']:.4f}")
    
    if 'mean_roc_auc' in metrics:
        logger.info(f"Mean ROC-AUC: {metrics['mean_roc_auc']:.4f}")
    
    logger.info("\n✅ Evaluación completada!")


def predict_image(args):
    """
    Predecir una imagen individual
    
    Args:
        args: Argumentos de línea de comandos
    """
    from data_loader import preprocess_image
    from config import CLASS_NAMES
    
    logger.info("\n" + "="*70)
    logger.info("CLOTHING AI CLASSIFIER - PREDICCIÓN")
    logger.info("="*70)
    
    # Cargar modelo
    model_path = Path(args.model_path)
    if not model_path.exists():
        logger.error(f"❌ Modelo no encontrado: {model_path}")
        return
    
    logger.info(f"\nCargando modelo: {model_path}")
    model = tf.keras.models.load_model(model_path)
    
    # Procesar imagen
    image_path = Path(args.image_path)
    if not image_path.exists():
        logger.error(f"❌ Imagen no encontrada: {image_path}")
        return
    
    logger.info(f"Procesando imagen: {image_path}")
    img_array = preprocess_image(image_path)
    
    # Predicción
    predictions = model.predict(img_array, verbose=0)
    predicted_class_idx = np.argmax(predictions[0])
    confidence = predictions[0][predicted_class_idx]
    
    # Mostrar resultados
    logger.info("\n" + "="*70)
    logger.info("RESULTADO DE PREDICCIÓN")
    logger.info("="*70)
    logger.info(f"Clase predicha: {CLASS_NAMES[predicted_class_idx]}")
    logger.info(f"Confianza: {confidence:.2%}")
    logger.info("\nTodas las probabilidades:")
    
    for i, class_name in enumerate(CLASS_NAMES):
        prob = predictions[0][i]
        bar = "█" * int(prob * 50)
        logger.info(f"  {class_name:25} {prob:.2%} {bar}")


def export_model(args):
    """
    Exportar modelo a diferentes formatos
    
    Args:
        args: Argumentos de línea de comandos
    """
    logger.info("\n" + "="*70)
    logger.info("EXPORTANDO MODELO")
    logger.info("="*70)
    
    model_path = Path(args.model_path)
    if not model_path.exists():
        logger.error(f"❌ Modelo no encontrado: {model_path}")
        return
    
    logger.info(f"\nCargando modelo: {model_path}")
    model = tf.keras.models.load_model(model_path)
    
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # TFLite
    if args.format in ['tflite', 'all']:
        logger.info("\n📦 Exportando a TensorFlow Lite...")
        converter = tf.lite.TFLiteConverter.from_keras_model(model)
        
        if args.optimize:
            converter.optimizations = [tf.lite.Optimize.DEFAULT]
        
        tflite_model = converter.convert()
        
        tflite_path = output_dir / "model.tflite"
        with open(tflite_path, 'wb') as f:
            f.write(tflite_model)
        
        logger.info(f"✅ TFLite guardado: {tflite_path}")
        logger.info(f"   Tamaño: {tflite_path.stat().st_size / 1024 / 1024:.2f} MB")
    
    # SavedModel
    if args.format in ['saved_model', 'all']:
        logger.info("\n📦 Exportando a SavedModel...")
        saved_model_path = output_dir / "saved_model"
        model.save(saved_model_path, save_format='tf')
        logger.info(f"✅ SavedModel guardado: {saved_model_path}")
    
    logger.info("\n✅ Exportación completada!")


def main():
    """Función principal"""
    parser = argparse.ArgumentParser(
        description="Clothing AI Classifier - Training & Evaluation"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Comando a ejecutar')
    
    # TRAIN
    train_parser = subparsers.add_parser('train', help='Entrenar modelo')
    train_parser.add_argument('--train-dir', type=str, default=str(TRAIN_DIR), help='Directorio de entrenamiento')
    train_parser.add_argument('--val-dir', type=str, default=str(VALIDATION_DIR), help='Directorio de validación')
    train_parser.add_argument('--epochs', type=int, default=EPOCHS, help='Número de épocas')
    train_parser.add_argument('--batch-size', type=int, default=BATCH_SIZE, help='Tamaño de batch')
    train_parser.add_argument('--learning-rate', type=float, default=INITIAL_LEARNING_RATE, help='Learning rate')
    train_parser.add_argument('--architecture', type=str, default='ResNet50', help='Arquitectura del modelo')
    train_parser.add_argument('--model-name', type=str, default=MODEL_H5_NAME, help='Nombre del modelo')
    train_parser.add_argument('--pretrained', action='store_true', default=True, help='Usar pesos pre-entrenados')
    train_parser.add_argument('--freeze-base', action='store_true', default=True, help='Congelar capas base')
    train_parser.add_argument('--augment', action='store_true', default=True, help='Usar data augmentation')
    train_parser.add_argument('--use-class-weights', action='store_true', help='Usar class weights')
    train_parser.add_argument('--fine-tune', action='store_true', help='Hacer fine-tuning')
    train_parser.add_argument('--fine-tune-epochs', type=int, default=10, help='Épocas de fine-tuning')
    train_parser.add_argument('--unfreeze-from', type=int, default=100, help='Capa desde donde descongelar')
    
    # EVALUATE
    eval_parser = subparsers.add_parser('evaluate', help='Evaluar modelo')
    eval_parser.add_argument('--model-path', type=str, required=True, help='Ruta al modelo')
    eval_parser.add_argument('--val-dir', type=str, default=str(VALIDATION_DIR), help='Directorio de validación/test')
    eval_parser.add_argument('--batch-size', type=int, default=BATCH_SIZE, help='Tamaño de batch')
    
    # PREDICT
    predict_parser = subparsers.add_parser('predict', help='Predecir imagen individual')
    predict_parser.add_argument('--model-path', type=str, required=True, help='Ruta al modelo')
    predict_parser.add_argument('--image-path', type=str, required=True, help='Ruta a la imagen')
    
    # EXPORT
    export_parser = subparsers.add_parser('export', help='Exportar modelo')
    export_parser.add_argument('--model-path', type=str, required=True, help='Ruta al modelo')
    export_parser.add_argument('--output-dir', type=str, default=str(TRAINED_MODEL_DIR), help='Directorio de salida')
    export_parser.add_argument('--format', type=str, choices=['tflite', 'saved_model', 'all'], default='tflite', help='Formato de exportación')
    export_parser.add_argument('--optimize', action='store_true', help='Optimizar modelo')
    
    args = parser.parse_args()
    
    if args.command == 'train':
        train_model(args)
    elif args.command == 'evaluate':
        evaluate_model(args)
    elif args.command == 'predict':
        predict_image(args)
    elif args.command == 'export':
        export_model(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
