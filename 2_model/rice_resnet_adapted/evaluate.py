"""
Clothing AI Classifier - Evaluation Module
===========================================
Evaluación del modelo y generación de métricas
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    classification_report, confusion_matrix,
    precision_recall_fscore_support,
    roc_curve, auc, roc_auc_score
)
from sklearn.preprocessing import label_binarize
import json
import logging
from pathlib import Path

from config import (
    CLASS_NAMES, NUM_CLASSES, IDX_TO_CLASS,
    TRAINED_MODEL_DIR, LOGS_DIR
)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ClothingEvaluator:
    """
    Evaluador del modelo de clasificación
    """
    
    def __init__(self, model, test_generator=None):
        """
        Args:
            model: Modelo Keras o ruta al modelo
            test_generator: Generador de datos de prueba
        """
        if isinstance(model, str) or isinstance(model, Path):
            self.model = keras.models.load_model(model)
            logger.info(f"Modelo cargado desde: {model}")
        else:
            self.model = model
        
        self.test_generator = test_generator
        self.predictions = None
        self.true_labels = None
        self.metrics = {}
    
    def evaluate(self, generator=None, verbose=1):
        """
        Evaluar el modelo en un conjunto de datos
        
        Args:
            generator: Generador de datos (usa test_generator si no se provee)
            verbose: Nivel de verbosidad
            
        Returns:
            Dict con métricas
        """
        if generator is None:
            generator = self.test_generator
        
        if generator is None:
            raise ValueError("Debe proporcionar un generador de datos")
        
        logger.info("\n" + "="*60)
        logger.info("EVALUANDO MODELO")
        logger.info("="*60)
        
        # Evaluación con Keras
        results = self.model.evaluate(generator, verbose=verbose)
        
        # Guardar métricas
        metrics_names = self.model.metrics_names
        self.metrics['keras_metrics'] = {
            name: float(value) for name, value in zip(metrics_names, results)
        }
        
        logger.info("\n📊 Métricas de Keras:")
        for name, value in self.metrics['keras_metrics'].items():
            logger.info(f"   {name}: {value:.4f}")
        
        return self.metrics
    
    def predict(self, generator=None, save_predictions=True):
        """
        Generar predicciones para todo el dataset
        
        Args:
            generator: Generador de datos
            save_predictions: Guardar predicciones en archivo
            
        Returns:
            predictions, true_labels
        """
        if generator is None:
            generator = self.test_generator
        
        logger.info("\n🔮 Generando predicciones...")
        
        # Resetear generador
        generator.reset()
        
        # Predicciones
        self.predictions = self.model.predict(
            generator,
            steps=len(generator),
            verbose=1
        )
        
        # Obtener etiquetas verdaderas
        self.true_labels = generator.classes
        
        logger.info(f"✅ Predicciones generadas: {self.predictions.shape}")
        logger.info(f"   True labels: {self.true_labels.shape}")
        
        if save_predictions:
            self._save_predictions()
        
        return self.predictions, self.true_labels
    
    def _save_predictions(self):
        """Guardar predicciones en archivo"""
        predictions_file = LOGS_DIR / "predictions.npz"
        
        np.savez(
            predictions_file,
            predictions=self.predictions,
            true_labels=self.true_labels,
            class_names=CLASS_NAMES
        )
        
        logger.info(f"✅ Predicciones guardadas en: {predictions_file}")
    
    def calculate_metrics(self):
        """Calcular métricas detalladas"""
        if self.predictions is None or self.true_labels is None:
            raise ValueError("Primero ejecuta predict()")
        
        # Predicted classes
        pred_classes = np.argmax(self.predictions, axis=1)
        
        # Accuracy
        accuracy = np.mean(pred_classes == self.true_labels)
        
        # Precision, Recall, F1-Score
        precision, recall, f1, support = precision_recall_fscore_support(
            self.true_labels,
            pred_classes,
            average=None,
            labels=range(NUM_CLASSES)
        )
        
        # Métricas por clase
        self.metrics['per_class'] = {}
        for i, class_name in enumerate(CLASS_NAMES):
            self.metrics['per_class'][class_name] = {
                'precision': float(precision[i]),
                'recall': float(recall[i]),
                'f1_score': float(f1[i]),
                'support': int(support[i])
            }
        
        # Métricas globales
        self.metrics['overall'] = {
            'accuracy': float(accuracy),
            'macro_precision': float(np.mean(precision)),
            'macro_recall': float(np.mean(recall)),
            'macro_f1': float(np.mean(f1)),
            'weighted_precision': float(np.average(precision, weights=support)),
            'weighted_recall': float(np.average(recall, weights=support)),
            'weighted_f1': float(np.average(f1, weights=support))
        }
        
        logger.info("\n📈 Métricas calculadas:")
        logger.info(f"   Accuracy: {accuracy:.4f}")
        logger.info(f"   Macro F1: {self.metrics['overall']['macro_f1']:.4f}")
        logger.info(f"   Weighted F1: {self.metrics['overall']['weighted_f1']:.4f}")
        
        return self.metrics
    
    def generate_classification_report(self, save_path=None):
        """Generar reporte de clasificación"""
        if self.predictions is None or self.true_labels is None:
            self.predict()
        
        pred_classes = np.argmax(self.predictions, axis=1)
        
        report = classification_report(
            self.true_labels,
            pred_classes,
            target_names=CLASS_NAMES,
            digits=4
        )
        
        print("\n" + "="*60)
        print("CLASSIFICATION REPORT")
        print("="*60)
        print(report)
        
        if save_path is None:
            save_path = LOGS_DIR / "classification_report.txt"
        
        with open(save_path, 'w') as f:
            f.write(report)
        
        logger.info(f"✅ Reporte guardado en: {save_path}")
        
        return report
    
    def plot_confusion_matrix(self, save_path=None, normalize=True):
        """
        Graficar matriz de confusión
        
        Args:
            save_path: Ruta donde guardar el gráfico
            normalize: Normalizar matriz (porcentajes)
        """
        if self.predictions is None or self.true_labels is None:
            self.predict()
        
        pred_classes = np.argmax(self.predictions, axis=1)
        
        # Calcular matriz de confusión
        cm = confusion_matrix(self.true_labels, pred_classes)
        
        if normalize:
            cm = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
            fmt = '.2%'
            title = 'Normalized Confusion Matrix'
        else:
            fmt = 'd'
            title = 'Confusion Matrix'
        
        # Crear gráfico
        plt.figure(figsize=(10, 8))
        sns.heatmap(
            cm,
            annot=True,
            fmt=fmt,
            cmap='Blues',
            xticklabels=CLASS_NAMES,
            yticklabels=CLASS_NAMES,
            cbar_kws={'label': 'Proportion' if normalize else 'Count'}
        )
        
        plt.title(title, fontsize=16, pad=20)
        plt.ylabel('True Label', fontsize=12)
        plt.xlabel('Predicted Label', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        plt.yticks(rotation=0)
        plt.tight_layout()
        
        if save_path is None:
            save_path = LOGS_DIR / f"confusion_matrix_{'normalized' if normalize else 'raw'}.png"
        
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✅ Matriz de confusión guardada en: {save_path}")
        
        return cm
    
    def plot_roc_curves(self, save_path=None):
        """Graficar curvas ROC para cada clase"""
        if self.predictions is None or self.true_labels is None:
            self.predict()
        
        # Binarizar etiquetas
        true_labels_bin = label_binarize(self.true_labels, classes=range(NUM_CLASSES))
        
        # Calcular ROC curve para cada clase
        fpr = {}
        tpr = {}
        roc_auc = {}
        
        plt.figure(figsize=(10, 8))
        
        colors = plt.cm.get_cmap('tab10')(np.linspace(0, 1, NUM_CLASSES))
        
        for i, (class_name, color) in enumerate(zip(CLASS_NAMES, colors)):
            fpr[i], tpr[i], _ = roc_curve(true_labels_bin[:, i], self.predictions[:, i])
            roc_auc[i] = auc(fpr[i], tpr[i])
            
            plt.plot(
                fpr[i], tpr[i],
                color=color,
                lw=2,
                label=f'{class_name} (AUC = {roc_auc[i]:.3f})'
            )
        
        # Línea diagonal
        plt.plot([0, 1], [0, 1], 'k--', lw=2, label='Random (AUC = 0.500)')
        
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate', fontsize=12)
        plt.ylabel('True Positive Rate', fontsize=12)
        plt.title('ROC Curves - Multi-class Classification', fontsize=16)
        plt.legend(loc="lower right", fontsize=10)
        plt.grid(alpha=0.3)
        plt.tight_layout()
        
        if save_path is None:
            save_path = LOGS_DIR / "roc_curves.png"
        
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✅ Curvas ROC guardadas en: {save_path}")
        
        # Guardar AUC scores
        self.metrics['roc_auc'] = {
            CLASS_NAMES[i]: float(roc_auc[i]) for i in range(NUM_CLASSES)
        }
        self.metrics['mean_roc_auc'] = float(np.mean(list(roc_auc.values())))
        
        return roc_auc
    
    def plot_prediction_confidence(self, save_path=None):
        """Graficar distribución de confianza en las predicciones"""
        if self.predictions is None or self.true_labels is None:
            self.predict()
        
        # Confianza máxima por predicción
        max_confidences = np.max(self.predictions, axis=1)
        pred_classes = np.argmax(self.predictions, axis=1)
        
        # Separar correctas e incorrectas
        correct_mask = pred_classes == self.true_labels
        correct_conf = max_confidences[correct_mask]
        incorrect_conf = max_confidences[~correct_mask]
        
        # Crear gráfico
        fig, axes = plt.subplots(1, 2, figsize=(15, 5))
        
        # Histograma
        axes[0].hist(correct_conf, bins=50, alpha=0.7, label='Correct', color='green', edgecolor='black')
        axes[0].hist(incorrect_conf, bins=50, alpha=0.7, label='Incorrect', color='red', edgecolor='black')
        axes[0].set_xlabel('Confidence', fontsize=12)
        axes[0].set_ylabel('Frequency', fontsize=12)
        axes[0].set_title('Prediction Confidence Distribution', fontsize=14)
        axes[0].legend()
        axes[0].grid(alpha=0.3)
        
        # Box plot por clase
        confidences_by_class = [max_confidences[pred_classes == i] for i in range(NUM_CLASSES)]
        axes[1].boxplot(confidences_by_class, labels=CLASS_NAMES)
        axes[1].set_xlabel('Class', fontsize=12)
        axes[1].set_ylabel('Confidence', fontsize=12)
        axes[1].set_title('Confidence Distribution by Class', fontsize=14)
        axes[1].tick_params(axis='x', rotation=45)
        axes[1].grid(alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = LOGS_DIR / "prediction_confidence.png"
        
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✅ Gráfico de confianza guardado en: {save_path}")
        
        # Estadísticas de confianza
        self.metrics['confidence'] = {
            'mean_confidence': float(np.mean(max_confidences)),
            'correct_mean_confidence': float(np.mean(correct_conf)),
            'incorrect_mean_confidence': float(np.mean(incorrect_conf)) if len(incorrect_conf) > 0 else 0.0
        }
    
    def save_metrics(self, filepath=None):
        """Guardar todas las métricas en JSON"""
        if not self.metrics:
            logger.warning("No hay métricas calculadas")
            return
        
        if filepath is None:
            filepath = LOGS_DIR / "evaluation_metrics.json"
        
        with open(filepath, 'w') as f:
            json.dump(self.metrics, f, indent=4)
        
        logger.info(f"✅ Métricas guardadas en: {filepath}")
    
    def full_evaluation(self):
        """Ejecutar evaluación completa"""
        logger.info("\n" + "="*60)
        logger.info("EVALUACIÓN COMPLETA DEL MODELO")
        logger.info("="*60)
        
        # 1. Predicciones
        self.predict()
        
        # 2. Métricas
        self.calculate_metrics()
        
        # 3. Reporte de clasificación
        self.generate_classification_report()
        
        # 4. Matriz de confusión
        self.plot_confusion_matrix(normalize=False)
        self.plot_confusion_matrix(normalize=True)
        
        # 5. Curvas ROC
        self.plot_roc_curves()
        
        # 6. Confianza en predicciones
        self.plot_prediction_confidence()
        
        # 7. Guardar métricas
        self.save_metrics()
        
        logger.info("\n✅ Evaluación completa finalizada")
        
        return self.metrics


def compare_models(model_paths, test_generator, model_names=None):
    """
    Comparar múltiples modelos
    
    Args:
        model_paths: Lista de rutas a modelos
        test_generator: Generador de datos de prueba
        model_names: Nombres de los modelos (opcional)
        
    Returns:
        Dict con métricas de todos los modelos
    """
    if model_names is None:
        model_names = [f"Model_{i+1}" for i in range(len(model_paths))]
    
    results = {}
    
    for name, path in zip(model_names, model_paths):
        logger.info(f"\nEvaluando {name}...")
        evaluator = ClothingEvaluator(path, test_generator)
        evaluator.full_evaluation()
        results[name] = evaluator.metrics
    
    # Crear tabla comparativa
    print("\n" + "="*60)
    print("COMPARACIÓN DE MODELOS")
    print("="*60)
    print(f"{'Modelo':<20} {'Accuracy':<12} {'F1-Score':<12} {'AUC':<12}")
    print("-"*60)
    
    for name, metrics in results.items():
        acc = metrics['overall']['accuracy']
        f1 = metrics['overall']['macro_f1']
        auc_score = metrics.get('mean_roc_auc', 0)
        print(f"{name:<20} {acc:<12.4f} {f1:<12.4f} {auc_score:<12.4f}")
    
    return results


if __name__ == "__main__":
    """
    Ejemplo de uso del evaluador
    """
    print("\n" + "="*60)
    print("TESTING EVALUATOR MODULE")
    print("="*60)
    
    print("\n⚠️  Este es un módulo de evaluación")
    print("Para evaluar el modelo, usar:")
    print("""
    from evaluate import ClothingEvaluator
    from data_loader import ClothingDataLoader
    
    # Cargar datos de prueba
    loader = ClothingDataLoader()
    _, test_gen = loader.create_generators()
    
    # Evaluar modelo
    evaluator = ClothingEvaluator('path/to/model.h5', test_gen)
    metrics = evaluator.full_evaluation()
    """)
