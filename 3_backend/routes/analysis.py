"""Analysis Routes
===============
Endpoints para análisis de imágenes con IA
"""

from flask import Blueprint, request, jsonify, send_from_directory
from middleware.auth_middleware import token_required
from middleware.role_middleware import admin_required, admin_or_seller
from services.prediction_service import PredictionService
from utils.image_processing import save_upload_file
from config import UPLOAD_FOLDER
import os

analysis_bp = Blueprint('analysis', __name__, url_prefix='/api/analysis')


@analysis_bp.route('/analyze', methods=['POST'])
@token_required
@admin_required
def analyze_image(current_user):
    """
    Analizar imagen con IA
    
    Form Data:
        file or image: Archivo de imagen
        update_inventory: true/false (opcional, default=false)
    """
    # Aceptar 'image' o 'file' como nombre del campo
    file = None
    if 'file' in request.files:
        file = request.files['file']
    elif 'image' in request.files:
        file = request.files['image']
    
    if not file or file.filename == '':
        return jsonify({'error': 'No image provided'}), 400
    
    # Validar extensión
    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    if ext not in ['jpg', 'jpeg', 'png']:
        return jsonify({'error': 'Invalid file type. Allowed: jpg, jpeg, png'}), 400
    
    # Validar tamaño (16MB max)
    file.seek(0, 2)
    size = file.tell()
    file.seek(0)
    
    max_bytes = 16 * 1024 * 1024
    if size > max_bytes:
        return jsonify({'error': 'File too large. Max size: 16MB'}), 413
    
    update_inventory = request.form.get('update_inventory', 'false').lower() == 'true'
    
    # Guardar archivo
    success, message, filepath = save_upload_file(
        file,
        UPLOAD_FOLDER,
        allowed_extensions={'jpg', 'jpeg', 'png'}
    )
    
    if not success:
        return jsonify({'error': message}), 400
    
    try:
        # Cargar el modelo si no está cargado
        model = PredictionService.get_model()
        if model is None:
            from utils.model_loader import ModelLoader
            loader = ModelLoader()
            loader.load_model()
            PredictionService._model = loader.get_model()
        
        if update_inventory:
            # Analizar y actualizar inventario
            result = PredictionService.analyze_and_update_inventory(
                filepath,
                current_user.id
            )
        else:
            # Solo analizar
            result = PredictionService.predict_image(
                filepath,
                current_user.id
            )
        
        if not result.get('success', False):
            return jsonify({'error': result.get('error', 'Unknown error')}), 500
        
        # Obtener el objeto Analysis de la BD si existe
        analysis_id = result.get('analysis_id')
        analysis_obj = None
        if analysis_id:
            from models.analysis import Analysis
            analysis_obj = Analysis.query.get(analysis_id)
        
        return jsonify({
            'message': 'Analysis completed successfully',
            'result': {
                'predicted_class': result['predicted_class'],
                'display_name': result['display_name'],
                'confidence': result['confidence'],
                'all_predictions': result['all_predictions'],
                'processing_time': result['processing_time'],
                'analysis_id': analysis_id
            },
            'inventory_updated': update_inventory and result.get('inventory_updated', False)
        }), 201
        
    except Exception as e:
        import traceback
        print(f"❌ Error en análisis: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


@analysis_bp.route('/history', methods=['GET'])
@token_required
@admin_or_seller
def get_analysis_history(current_user):
    """
    Obtener historial de análisis con filtros opcionales
    
    Admins pueden ver todos los análisis, sellers solo ven los suyos.
    
    Query params:
        limit: Número máximo de resultados (default=50)
        type: Filtrar por tipo de prenda (ej: buzo_mujer_jogger)
        start_date: Fecha de inicio (formato YYYY-MM-DD)
        end_date: Fecha de fin (formato YYYY-MM-DD)
        user_id: Filtrar por usuario (solo para admins)
    """
    from datetime import datetime
    from sqlalchemy import and_
    from models.analysis import Analysis
    from database.db import db
    
    limit = request.args.get('limit', 50, type=int)
    user_id = request.args.get('user_id', type=int)
    clothing_type = request.args.get('type', '')
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    
    # Limitar el límite a 200
    limit = min(limit, 200)
    
    # Construir query
    query = Analysis.query
    
    # Si es seller, solo ver sus propios análisis
    if current_user.is_seller():
        query = query.filter_by(user_id=current_user.id)
    elif user_id:
        # Si es admin y especifica user_id, filtrar por ese usuario
        query = query.filter_by(user_id=user_id)
    
    # Filtro por tipo de prenda
    if clothing_type:
        query = query.filter_by(predicted_class=clothing_type)
    
    # Filtro por fecha de inicio
    if start_date:
        try:
            start_datetime = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(Analysis.created_at >= start_datetime)
        except ValueError:
            return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400
    
    # Filtro por fecha de fin
    if end_date:
        try:
            end_datetime = datetime.strptime(end_date, '%Y-%m-%d')
            # Incluir todo el día
            from datetime import timedelta
            end_datetime = end_datetime + timedelta(days=1)
            query = query.filter(Analysis.created_at < end_datetime)
        except ValueError:
            return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400
    
    # Obtener resultados
    analyses = query.order_by(Analysis.created_at.desc()).limit(limit).all()
    
    return jsonify([a.to_dict() for a in analyses]), 200


@analysis_bp.route('/my-history', methods=['GET'])
@token_required
def get_my_analysis_history(current_user):
    """
    Obtener historial de análisis del usuario actual
    
    Query params:
        limit: Número máximo de resultados (default=50)
    """
    limit = request.args.get('limit', 50, type=int)
    limit = min(limit, 200)
    
    analyses = PredictionService.get_user_analyses(current_user.id, limit)
    
    return jsonify({
        'count': len(analyses),
        'analyses': [a.to_dict() for a in analyses]
    }), 200


@analysis_bp.route('/<int:analysis_id>', methods=['GET'])
@token_required
def get_analysis(current_user, analysis_id):
    """
    Obtener análisis por ID
    """
    analysis = PredictionService.get_analysis_by_id(analysis_id)
    
    if not analysis:
        return jsonify({'error': 'Analysis not found'}), 404
    
    # Solo admin o el usuario que creó el análisis puede verlo
    if not current_user.is_admin() and analysis.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    return jsonify(analysis.to_dict()), 200


@analysis_bp.route('/<int:analysis_id>', methods=['DELETE'])
@token_required
@admin_required
def delete_analysis(current_user, analysis_id):
    """
    Eliminar análisis
    """
    success, error = PredictionService.delete_analysis(analysis_id)
    
    if not success:
        return jsonify({'error': error}), 404 if 'not found' in error else 500
    
    return jsonify({
        'message': 'Analysis deleted successfully'
    }), 200


@analysis_bp.route('/statistics', methods=['GET'])
@token_required
@admin_required
def get_statistics(current_user):
    """
    Obtener estadísticas de análisis
    
    Query params:
        days: Número de días atrás (default=30)
    """
    from datetime import datetime, timedelta
    from sqlalchemy import func
    from models.analysis import Analysis
    from database.db import db
    
    days = request.args.get('days', 30, type=int)
    start_date = datetime.now() - timedelta(days=days)
    
    # Total de análisis
    total_analyses = Analysis.query.filter(
        Analysis.created_at >= start_date
    ).count()
    
    # Análisis por clase
    analyses_by_class = db.session.query(
        Analysis.predicted_class,
        func.count(Analysis.id).label('count'),
        func.avg(Analysis.confidence).label('avg_confidence')
    ).filter(
        Analysis.created_at >= start_date
    ).group_by(Analysis.predicted_class).all()
    
    # Análisis por usuario
    analyses_by_user = db.session.query(
        Analysis.user_id,
        func.count(Analysis.id).label('count')
    ).filter(
        Analysis.created_at >= start_date
    ).group_by(Analysis.user_id).all()
    
    return jsonify({
        'period_days': days,
        'total_analyses': total_analyses,
        'by_class': [
            {
                'class': item[0],
                'count': item[1],
                'avg_confidence': float(item[2])
            }
            for item in analyses_by_class
        ],
        'by_user': [
            {
                'user_id': item[0],
                'count': item[1]
            }
            for item in analyses_by_user
        ]
    }), 200


@analysis_bp.route('/<int:analysis_id>/confirm', methods=['PATCH'])
@token_required
@admin_required
def confirm_analysis(current_user, analysis_id):
    """
    Confirmar o corregir el tipo final de un análisis
    Body JSON: { "final_class": "polera_unisex" }
    """
    from models.analysis import Analysis
    data = request.get_json()
    final_class = data.get('final_class')
    if final_class not in ['polera_unisex', 'buzo_mujer_jogger', 'buzo_varon', 'buzo_mujer_palazzo']:
        return jsonify({'error': 'Clase final inválida'}), 400
    analysis = Analysis.query.get(analysis_id)
    if not analysis:
        return jsonify({'error': 'Análisis no encontrado'}), 404
    analysis.final_class = final_class
    from database.db import db
    db.session.commit()
    return jsonify({'message': 'Análisis confirmado', 'analysis': analysis.to_dict()}), 200


@analysis_bp.route('/uploads/<path:filename>', methods=['GET'])
def serve_uploaded_image(filename):
    """
    Servir imágenes de análisis desde la carpeta de uploads usando rutas relativas.
    """
    uploads_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads')
    return send_from_directory(uploads_dir, filename)
