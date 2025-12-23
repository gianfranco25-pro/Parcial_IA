"""
Clothing AI Classifier - Training Module
=========================================
Lógica de entrenamiento con callbacks y monitoreo
"""

import os
import json
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.callbacks import (
    ModelCheckpoint, EarlyStopping, ReduceLROnPlateau,
    TensorBoard, CSVLogger, LearningRateScheduler
)
from datetime import datetime
import logging

from config import (
    TRAINED_MODEL_DIR, TENSORBOARD_DIR, LOGS_DIR,
    EPOCHS, INITIAL_LEARNING_RATE, MIN_LEARNING_RATE,
    OPTIMIZER, OPTIMIZER_PARAMS, LOSS_FUNCTION, METRICS,
    USE_EARLY_STOPPING, EARLY_STOPPING_PATIENCE, EARLY_STOPPING_MONITOR,
    EARLY_STOPPING_MODE, EARLY_STOPPING_MIN_DELTA,
    USE_MODEL_CHECKPOINT, CHECKPOINT_MONITOR, CHECKPOINT_MODE,
    CHECKPOINT_SAVE_BEST_ONLY, CHECKPOINT_SAVE_WEIGHTS_ONLY,
    USE_REDUCE_LR, REDUCE_LR_FACTOR, REDUCE_LR_PATIENCE,
    REDUCE_LR_MIN_LR, REDUCE_LR_MONITOR,
    USE_TENSORBOARD, TENSORBOARD_UPDATE_FREQ, TENSORBOARD_HISTOGRAM_FREQ,
    USE_CSV_LOGGER, USE_LEARNING_RATE_SCHEDULE,
    MODEL_H5_NAME
)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ClothingTrainer:
    """
    Entrenador del modelo de clasificación
    """
    
    def __init__(self, model, train_generator, val_generator, class_weights=None):
        """
        Args:
            model: Modelo Keras a entrenar
            train_generator: Generador de datos de entrenamiento
            val_generator: Generador de datos de validación
            class_weights: Pesos de clases (opcional)
        """
        self.model = model
        self.train_generator = train_generator
        self.val_generator = val_generator
        self.class_weights = class_weights
        self.history = None
        self.run_name = datetime.now().strftime("%Y%m%d-%H%M%S")
        
        logger.info(f"Trainer inicializado - Run: {self.run_name}")
    
    def compile_model(self, learning_rate=INITIAL_LEARNING_RATE):
        """
        Compilar el modelo con optimizador y métricas
        
        Args:
            learning_rate: Learning rate inicial
        """
        # Crear optimizador
        if OPTIMIZER.lower() == "adam":
            optimizer = keras.optimizers.Adam(
                learning_rate=learning_rate,
                **OPTIMIZER_PARAMS
            )
        elif OPTIMIZER.lower() == "sgd":
            optimizer = keras.optimizers.SGD(
                learning_rate=learning_rate,
                momentum=0.9,
                nesterov=True
            )
        elif OPTIMIZER.lower() == "rmsprop":
            optimizer = keras.optimizers.RMSprop(
                learning_rate=learning_rate
            )
        else:
            raise ValueError(f"Optimizador no soportado: {OPTIMIZER}")
        
        # Compilar modelo
        self.model.compile(
            optimizer=optimizer,
            loss=LOSS_FUNCTION,
            metrics=self._get_metrics()
        )
        
        logger.info(f"✅ Modelo compilado:")
        logger.info(f"   Optimizador: {OPTIMIZER}")
        logger.info(f"   Learning rate: {learning_rate}")
        logger.info(f"   Loss: {LOSS_FUNCTION}")
        logger.info(f"   Métricas: {METRICS}")
    
    def _get_metrics(self):
        """Obtener lista de métricas configuradas"""
        metrics_list = []
        
        for metric in METRICS:
            if metric.lower() == "accuracy":
                metrics_list.append('accuracy')
            elif metric.lower() == "top_2_accuracy":
                metrics_list.append(keras.metrics.TopKCategoricalAccuracy(k=2, name='top_2_accuracy'))
            elif metric.lower() == "precision":
                metrics_list.append(keras.metrics.Precision(name='precision'))
            elif metric.lower() == "recall":
                metrics_list.append(keras.metrics.Recall(name='recall'))
            elif metric.lower() == "auc":
                metrics_list.append(keras.metrics.AUC(name='auc'))
        
        return metrics_list
    
    def create_callbacks(self):
        """Crear lista de callbacks para el entrenamiento"""
        callbacks = []
        
        # Early Stopping
        if USE_EARLY_STOPPING:
            early_stopping = EarlyStopping(
                monitor=EARLY_STOPPING_MONITOR,
                patience=EARLY_STOPPING_PATIENCE,
                mode=EARLY_STOPPING_MODE,
                min_delta=EARLY_STOPPING_MIN_DELTA,
                restore_best_weights=True,
                verbose=1
            )
            callbacks.append(early_stopping)
            logger.info(f"✅ EarlyStopping activado (patience={EARLY_STOPPING_PATIENCE})")
        
        # Model Checkpoint
        if USE_MODEL_CHECKPOINT:
            checkpoint_path = TRAINED_MODEL_DIR / f"best_model_{self.run_name}.h5"
            checkpoint = ModelCheckpoint(
                filepath=str(checkpoint_path),
                monitor=CHECKPOINT_MONITOR,
                mode=CHECKPOINT_MODE,
                save_best_only=CHECKPOINT_SAVE_BEST_ONLY,
                save_weights_only=CHECKPOINT_SAVE_WEIGHTS_ONLY,
                verbose=1
            )
            callbacks.append(checkpoint)
            logger.info(f"✅ ModelCheckpoint activado: {checkpoint_path}")
        
        # Reduce Learning Rate
        if USE_REDUCE_LR:
            reduce_lr = ReduceLROnPlateau(
                monitor=REDUCE_LR_MONITOR,
                factor=REDUCE_LR_FACTOR,
                patience=REDUCE_LR_PATIENCE,
                min_lr=REDUCE_LR_MIN_LR,
                verbose=1
            )
            callbacks.append(reduce_lr)
            logger.info(f"✅ ReduceLROnPlateau activado (factor={REDUCE_LR_FACTOR})")
        
        # TensorBoard
        if USE_TENSORBOARD:
            tensorboard_dir = TENSORBOARD_DIR / self.run_name
            tensorboard = TensorBoard(
                log_dir=str(tensorboard_dir),
                histogram_freq=TENSORBOARD_HISTOGRAM_FREQ,
                write_graph=True,
                write_images=True,
                update_freq=TENSORBOARD_UPDATE_FREQ
            )
            callbacks.append(tensorboard)
            logger.info(f"✅ TensorBoard activado: {tensorboard_dir}")
            logger.info(f"   Comando: tensorboard --logdir={TENSORBOARD_DIR}")
        
        # CSV Logger
        if USE_CSV_LOGGER:
            csv_path = LOGS_DIR / f"training_{self.run_name}.csv"
            csv_logger = CSVLogger(str(csv_path), separator=',', append=False)
            callbacks.append(csv_logger)
            logger.info(f"✅ CSVLogger activado: {csv_path}")
        
        # Learning Rate Schedule (opcional)
        if USE_LEARNING_RATE_SCHEDULE:
            def lr_schedule(epoch, lr):
                """Decaimiento exponencial del learning rate"""
                if epoch < 10:
                    return lr
                else:
                    return lr * tf.math.exp(-0.1)
            
            lr_scheduler = LearningRateScheduler(lr_schedule, verbose=1)
            callbacks.append(lr_scheduler)
            logger.info(f"✅ LearningRateScheduler activado")
        
        return callbacks
    
    def train(self, epochs=EPOCHS, initial_epoch=0, verbose=1):
        """
        Entrenar el modelo
        
        Args:
            epochs: Número de épocas
            initial_epoch: Época inicial (para continuar entrenamiento)
            verbose: Nivel de verbosidad
            
        Returns:
            History object
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"INICIANDO ENTRENAMIENTO")
        logger.info(f"{'='*60}")
        logger.info(f"Épocas: {epochs}")
        logger.info(f"Steps por época (train): {len(self.train_generator)}")
        logger.info(f"Steps por época (val): {len(self.val_generator)}")
        
        # Crear callbacks
        callbacks = self.create_callbacks()
        
        # Entrenar
        try:
            self.history = self.model.fit(
                self.train_generator,
                epochs=epochs,
                initial_epoch=initial_epoch,
                validation_data=self.val_generator,
                callbacks=callbacks,
                class_weight=self.class_weights,
                verbose=verbose
            )
            
            logger.info(f"\n{'='*60}")
            logger.info(f"✅ ENTRENAMIENTO COMPLETADO")
            logger.info(f"{'='*60}")
            
            # Guardar historial
            self._save_training_history()
            
            return self.history
            
        except KeyboardInterrupt:
            logger.warning("\n⚠️  Entrenamiento interrumpido por el usuario")
            return self.history
        
        except Exception as e:
            logger.error(f"\n❌ Error durante el entrenamiento: {e}")
            raise
    
    def _save_training_history(self):
        """Guardar historial de entrenamiento en JSON"""
        if self.history is None:
            return
        
        history_path = LOGS_DIR / f"history_{self.run_name}.json"
        
        # Convertir history a dict serializable
        history_dict = {}
        for key, values in self.history.history.items():
            history_dict[key] = [float(v) for v in values]
        
        # Agregar metadata
        history_dict['metadata'] = {
            'run_name': self.run_name,
            'epochs': len(history_dict['loss']),
            'best_val_loss': float(min(history_dict.get('val_loss', [float('inf')]))),
            'best_val_accuracy': float(max(history_dict.get('val_accuracy', [0]))),
        }
        
        with open(history_path, 'w') as f:
            json.dump(history_dict, f, indent=4)
        
        logger.info(f"✅ Historial guardado en: {history_path}")
    
    def save_final_model(self, model_name=None):
        """
        Guardar el modelo final
        
        Args:
            model_name: Nombre del archivo (opcional)
        """
        if model_name is None:
            model_name = MODEL_H5_NAME
        
        model_path = TRAINED_MODEL_DIR / model_name
        self.model.save(str(model_path))
        
        logger.info(f"✅ Modelo guardado en: {model_path}")
        
        # Guardar metadata
        self._save_model_metadata(model_path)
    
    def _save_model_metadata(self, model_path):
        """Guardar metadata del modelo"""
        metadata = {
            'model_name': model_path.name,
            'run_name': self.run_name,
            'architecture': self.model.name,
            'total_params': int(self.model.count_params()),
            'input_shape': list(self.model.input_shape[1:]),
            'output_shape': list(self.model.output_shape[1:]),
            'optimizer': OPTIMIZER,
            'loss': LOSS_FUNCTION,
            'metrics': METRICS,
            'epochs_trained': len(self.history.history['loss']) if self.history else 0,
            'timestamp': datetime.now().isoformat()
        }
        
        # Agregar métricas finales si existen
        if self.history:
            metadata['final_metrics'] = {
                'train_loss': float(self.history.history['loss'][-1]),
                'train_accuracy': float(self.history.history['accuracy'][-1]),
                'val_loss': float(self.history.history['val_loss'][-1]),
                'val_accuracy': float(self.history.history['val_accuracy'][-1]),
            }
        
        metadata_path = model_path.parent / (model_path.stem + '_metadata.json')
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=4)
        
        logger.info(f"✅ Metadata guardada en: {metadata_path}")
    
    def plot_training_history(self, save_path=None):
        """Visualizar historial de entrenamiento"""
        if self.history is None:
            logger.warning("No hay historial de entrenamiento disponible")
            return
        
        import matplotlib.pyplot as plt
        
        history = self.history.history
        epochs_range = range(1, len(history['loss']) + 1)
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle(f'Training History - {self.run_name}', fontsize=16)
        
        # Loss
        axes[0, 0].plot(epochs_range, history['loss'], label='Train Loss')
        axes[0, 0].plot(epochs_range, history['val_loss'], label='Val Loss')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Loss')
        axes[0, 0].set_title('Loss Over Time')
        axes[0, 0].legend()
        axes[0, 0].grid(True)
        
        # Accuracy
        axes[0, 1].plot(epochs_range, history['accuracy'], label='Train Accuracy')
        axes[0, 1].plot(epochs_range, history['val_accuracy'], label='Val Accuracy')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Accuracy')
        axes[0, 1].set_title('Accuracy Over Time')
        axes[0, 1].legend()
        axes[0, 1].grid(True)
        
        # Learning Rate (si está disponible)
        if 'lr' in history:
            axes[1, 0].plot(epochs_range, history['lr'])
            axes[1, 0].set_xlabel('Epoch')
            axes[1, 0].set_ylabel('Learning Rate')
            axes[1, 0].set_title('Learning Rate Schedule')
            axes[1, 0].set_yscale('log')
            axes[1, 0].grid(True)
        
        # Diferencia Train-Val (overfitting check)
        train_val_diff = np.array(history['accuracy']) - np.array(history['val_accuracy'])
        axes[1, 1].plot(epochs_range, train_val_diff)
        axes[1, 1].axhline(y=0, color='r', linestyle='--')
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('Train Acc - Val Acc')
        axes[1, 1].set_title('Overfitting Check')
        axes[1, 1].grid(True)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = LOGS_DIR / f"training_history_{self.run_name}.png"
        
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✅ Gráfico guardado en: {save_path}")


def resume_training(model_path, train_generator, val_generator, 
                   epochs=EPOCHS, initial_epoch=0):
    """
    Continuar entrenamiento desde un modelo guardado
    
    Args:
        model_path: Ruta al modelo guardado
        train_generator: Generador de entrenamiento
        val_generator: Generador de validación
        epochs: Épocas totales
        initial_epoch: Época desde donde continuar
        
    Returns:
        Modelo entrenado
    """
    logger.info(f"Continuando entrenamiento desde: {model_path}")
    
    # Cargar modelo
    model = keras.models.load_model(model_path)
    
    # Crear trainer
    trainer = ClothingTrainer(model, train_generator, val_generator)
    
    # Compilar (mantiene pesos pero actualiza optimizador)
    trainer.compile_model()
    
    # Entrenar
    trainer.train(epochs=epochs, initial_epoch=initial_epoch)
    
    return trainer.model


if __name__ == "__main__":
    """
    Ejemplo de uso del trainer
    """
    print("\n" + "="*60)
    print("TESTING TRAINER MODULE")
    print("="*60)
    
    print("\n⚠️  Este es un módulo de entrenamiento")
    print("Para entrenar el modelo, usar main.py")
    print("\nEjemplo de uso:")
    print("""
    from model_builder import ClothingClassifierBuilder
    from data_loader import ClothingDataLoader
    from train import ClothingTrainer
    
    # Crear modelo
    builder = ClothingClassifierBuilder()
    model = builder.build_model()
    
    # Cargar datos
    loader = ClothingDataLoader()
    train_gen, val_gen = loader.create_generators()
    
    # Entrenar
    trainer = ClothingTrainer(model, train_gen, val_gen)
    trainer.compile_model()
    trainer.train(epochs=50)
    trainer.save_final_model()
    """)
