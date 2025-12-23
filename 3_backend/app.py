"""Flask Application
==================

"""

import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager

# Configuración
from config import config_by_name

# Database
from database.db import db, init_db

# Routes
from routes.auth import auth_bp
from routes.analysis import analysis_bp
from routes.inventory import inventory_bp
from routes.sales import sales_bp
from routes.user import user_bp
from routes.admin import admin_bp
from routes.settings import settings_bp

# Utilidades
from utils.model_loader import preload_model


def create_app(config_name='development'):
    """
    Factory para crear la aplicación Flask
    
    Args:
        config_name: Nombre de la configuración ('development', 'production', 'testing')
        
    Returns:
        Flask app configurada
    """
    app = Flask(__name__)
    
    # Cargar configuración
    app.config.from_object(config_by_name[config_name])
    
    # Inicializar extensiones
    db.init_app(app)
    
    # CORS Configuration - Configuración más permisiva para desarrollo
    CORS(app, 
         origins=["http://localhost:3000", "http://localhost:5000"],
         allow_headers=["Content-Type", "Authorization", "Accept"],
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
         supports_credentials=True,  # Permitir credentials para Authorization header
         max_age=3600
    )
    
    # Middleware para logear headers en requests
    @app.before_request
    def log_request_headers():
        from flask import request
        print(f"\n{'='*80}")
        print(f"📨 REQUEST HEADERS LOG")
        print(f"{'='*80}")
        print(f"   Method: {request.method}")
        print(f"   Path: {request.path}")
        print(f"   Origin: {request.headers.get('Origin', 'N/A')}")
        print(f"   Remote Address: {request.remote_addr}")
        
        # Check Authorization specifically
        auth_header = request.headers.get('Authorization')
        if auth_header:
            print(f"   ✅ Authorization PRESENTE")
            print(f"      Tipo: {auth_header.split()[0] if auth_header else 'N/A'}")
            print(f"      Valor: {auth_header[:50]}...")
        else:
            print(f"   ❌ Authorization NO PRESENTE")
            print(f"      (intentando case variations...)")
            print(f"         authorization: {request.headers.get('authorization')}")
            print(f"         AUTHORIZATION: {request.headers.get('AUTHORIZATION')}")
        
        print(f"\n   📋 Todos los headers:")
        for key in sorted(request.headers.keys()):
            value = request.headers.get(key)
            if key.lower() == 'authorization':
                value = value[:30] + '...' if value else value
            print(f"      {key}: {value}")
        
        print(f"{'='*80}")
    
    # JWT
    jwt = JWTManager(app)
    
    # Registrar Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(sales_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(settings_bp)
    
    # ============================================
    # ALIAS DE RUTAS PARA CUMPLIR EXAMEN
    # Rutas sin prefijo /api/ que redirigen a las rutas con prefijo
    # ============================================
    register_exam_routes(app)
    
    # Contexto de aplicación
    with app.app_context():
        # Crear tablas
        db.create_all()
        print("✅ Tablas de base de datos creadas/verificadas")
        
        # Inicializar inventario si no existe
        from services.inventory_service import InventoryService
        try:
            InventoryService.initialize_inventory()
        except:
            pass  # Ya existe
        
        # Inicializar configuraciones por defecto
        from models.settings import Settings
        try:
            Settings.initialize_defaults()
        except:
            pass  # Ya existen
    
    # Error handlers
    register_error_handlers(app)
    
    # Rutas de prueba
    register_test_routes(app)
    
    # Precargar modelo IA (SIEMPRE)
    try:
        print("\n🤖 Cargando modelo de IA...")
        preload_model()
        print("✅ Modelo cargado exitosamente\n")
    except Exception as e:
        print(f"⚠️  No se pudo precargar el modelo: {str(e)}\n")
    
    return app


def register_error_handlers(app):
    """
    Registrar manejadores de errores
    """
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'Bad Request',
            'message': str(error)
        }), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'error': 'Unauthorized',
            'message': 'Authentication required'
        }), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'error': 'Forbidden',
            'message': 'You do not have permission to access this resource'
        }), 403
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'error': 'Not Found',
            'message': 'The requested resource was not found'
        }), 404
    
    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            'error': 'Method Not Allowed',
            'message': 'The method is not allowed for this endpoint'
        }), 405
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred'
        }), 500
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        app.logger.error(f"Unhandled exception: {str(error)}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': str(error)
        }), 500


def register_test_routes(app):
    """
    Registrar rutas de prueba y utilidad
    """
    
    @app.route('/')
    def index():
        return jsonify({
            'message': 'ClothingAI-Classifier API',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'auth': '/api/auth',
                'analysis': '/api/analysis',
                'inventory': '/api/inventory',
                'sales': '/api/sales',
                'users': '/api/users',
                'admin': '/api/admin'
            }
        }), 200
    
    @app.route('/api/uploads/<path:filename>')
    def serve_uploaded_file(filename):
        """Servir archivos subidos desde la carpeta uploads"""
        from config import Config
        uploads_dir = str(Config.UPLOAD_FOLDER)
        return send_from_directory(uploads_dir, filename)
    
    @app.route('/health')
    def health_check():
        """Endpoint para verificar estado del servicio"""
        from utils.model_loader import model_loader
        
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'model_loaded': model_loader.is_loaded()
        }), 200
    
    @app.route('/api/debug/headers', methods=['GET', 'OPTIONS'])
    def debug_headers():
        """Endpoint de debug para ver qué headers se están recibiendo"""
        from flask import request
        
        print("\n" + "="*80)
        print("🔍 DEBUG ENDPOINT: Headers Recibidos")
        print("="*80)
        
        # Obtener todos los headers
        all_headers = dict(request.headers)
        
        print(f"📨 MÉTODO: {request.method}")
        print(f"📍 PATH: {request.path}")
        print(f"🌍 ORIGEN: {request.origin}")
        print(f"📦 CONTENT-TYPE: {request.content_type}")
        
        print("\n📋 TODOS LOS HEADERS RECIBIDOS:")
        for key, value in all_headers.items():
            # Oscurecer el token si está presente
            if key.lower() == 'authorization':
                display_value = value[:20] + '...' if len(value) > 20 else value
            else:
                display_value = value
            print(f"   {key}: {display_value}")
        
        # Verificar específicamente el Authorization header
        auth_header = request.headers.get('Authorization')
        print(f"\n🔑 AUTHORIZATION HEADER:")
        if auth_header:
            print(f"   ✅ PRESENTE: {auth_header[:30]}...")
        else:
            print(f"   ❌ NO PRESENTE")
            print(f"   Intentando get() con variaciones...")
            print(f"      'authorization': {request.headers.get('authorization')}")
            print(f"      'auth': {request.headers.get('auth')}")
        
        print("\n" + "="*80)
        
        return jsonify({
            'debug': {
                'method': request.method,
                'path': request.path,
                'origin': request.origin,
                'content_type': request.content_type,
            },
            'headers': all_headers,
            'authorization': {
                'present': auth_header is not None,
                'value': auth_header[:30] + '...' if auth_header else None,
                'full_value': auth_header  # Para testing
            }
        }), 200
    
    @app.route('/api/test', methods=['GET', 'OPTIONS'])
    def test_endpoint():
        """Endpoint simple de testing - NO requiere auth pero acepta headers"""
        from flask import request
        
        print("\n" + "="*80)
        print("🧪 TEST ENDPOINT - Sin autenticación requerida")
        print("="*80)
        
        auth_header = request.headers.get('Authorization')
        if auth_header:
            print(f"✅ Authorization header recibido: {auth_header[:30]}...")
        else:
            print(f"⚠️  No Authorization header")
        
        print(f"{'='*80}\n")
        
        return jsonify({
            'status': 'ok',
            'message': 'Test endpoint working',
            'has_authorization': auth_header is not None,
            'authorization_value': auth_header[:30] + '...' if auth_header else None
        }), 200
    
    @app.route('/api/config')
    def get_config_info():
        """Obtener información de configuración pública"""
        from config import CLOTHING_CLASSES, CLASS_DISPLAY_NAMES
        
        return jsonify({
            'clothing_classes': CLOTHING_CLASSES,
            'class_display_names': CLASS_DISPLAY_NAMES,
            'max_upload_size_mb': app.config.get('MAX_CONTENT_LENGTH', 0) / (1024 * 1024)
        }), 200


def register_exam_routes(app):
    """
    Registrar rutas alias para cumplir con requisitos del examen
    Rutas sin prefijo /api/ que redirigen a las rutas con prefijo
    """
    from flask import request, jsonify
    from services.auth_service import AuthService
    from middleware.auth_middleware import token_required
    
    @app.route('/register', methods=['POST'])
    def exam_register():
        """
        POST /register - Alias de /api/auth/register
        Cumple requisito del examen de ruta sin prefijo
        """
        from utils.validators import validate_email, validate_password, validate_username
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        role = data.get('role', 'seller')
        first_name = data.get('first_name')
        last_name = data.get('last_name')
        phone = data.get('phone')
        
        # Validaciones
        if not username or not email or not password:
            return jsonify({'error': 'Missing required fields'}), 400
        
        valid, msg = validate_username(username)
        if not valid:
            return jsonify({'error': msg}), 400
        
        valid, msg = validate_email(email)
        if not valid:
            return jsonify({'error': msg}), 400
        
        valid, msg = validate_password(password)
        if not valid:
            return jsonify({'error': msg}), 400
        
        if role not in ['admin', 'seller']:
            return jsonify({'error': 'Invalid role. Must be admin or seller'}), 400
        
        # Registrar usuario
        user, error = AuthService.register_user(
            username=username,
            email=email,
            password=password,
            role=role,
            first_name=first_name,
            last_name=last_name,
            phone=phone
        )
        
        if error:
            return jsonify({'message': error}), 400
        
        return jsonify({
            'message': 'User registered successfully',
            'user': user.to_dict()
        }), 201
    
    @app.route('/login', methods=['POST'])
    def exam_login():
        """
        POST /login - Alias de /api/auth/login
        Cumple requisito del examen de ruta sin prefijo
        """
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Missing username or password'}), 400
        
        # Login
        token, user, error = AuthService.login(username, password)
        
        if error:
            return jsonify({'error': error}), 401
        
        return jsonify({
            'token': token,
            'user': user.to_dict()
        }), 200
    
    @app.route('/profile', methods=['GET'])
    @token_required
    def exam_profile(current_user):
        """
        GET /profile - Alias de /api/auth/profile
        """
        return jsonify(current_user.to_dict()), 200
    
    @app.route('/analyze-image', methods=['POST'])
    @token_required
    def exam_analyze_image(current_user):
        """
        POST /analyze-image - Análisis de imágenes con IA
        Ruta protegida que clasifica prendas de ropa usando el modelo entrenado
        """
        from services.prediction_service import PredictionService
        from utils.image_processing import save_upload_file
        from config import UPLOAD_FOLDER
        import os
        
        # Aceptar 'image' o 'file' como nombre del campo
        file = request.files.get('file') or request.files.get('image')
        
        if not file or file.filename == '':
            return jsonify({'error': 'No image provided'}), 400
        
        # Validar extensión
        ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
        if ext not in ['jpg', 'jpeg', 'png']:
            return jsonify({'error': 'Invalid file type. Allowed: jpg, jpeg, png'}), 400
        
        try:
            # Guardar imagen
            success, message, filepath = save_upload_file(
                file, 
                UPLOAD_FOLDER,
                allowed_extensions={'jpg', 'jpeg', 'png'},
                max_size_mb=16
            )
            
            if not success:
                return jsonify({'error': message}), 400
            
            # Predecir
            result = PredictionService.predict_image(filepath, current_user.id)
            
            print(f"\n{'='*80}")
            print(f"🤖 RESULTADO DE PREDICCIÓN:")
            print(f"{'='*80}")
            print(f"Result: {result}")
            print(f"Type: {type(result)}")
            print(f"Keys: {result.keys() if isinstance(result, dict) else 'N/A'}")
            print(f"{'='*80}\n")
            
            response_data = {
                'message': 'Image analyzed successfully',
                'analysis': result
            }
            
            print(f"📤 RESPONSE DATA: {response_data}")
            
            return jsonify(response_data), 200
            
        except Exception as e:
            app.logger.error(f"Error analyzing image: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    print("✅ Exam alias routes registered:")
    print("   POST   /register")
    print("   POST   /login")
    print("   GET    /profile")
    print("   POST   /analyze-image")


if __name__ == '__main__':
    # Obtener configuración desde variable de entorno
    config_name = os.getenv('FLASK_ENV', 'development')
    
    # Crear aplicación
    app = create_app(config_name)
    
    # Configuración del servidor
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    debug = config_name == 'development'
    
    print("\n" + "="*60)
    print("   👗 ClothingAI-Classifier Backend API")
    print("="*60)
    print(f"   Environment: {config_name}")
    print(f"   Host: {host}")
    print(f"   Port: {port}")
    print(f"   Debug: {debug}")
    print("="*60 + "\n")
    
    # Ejecutar servidor
    app.run(
        host=host,
        port=port,
        debug=debug,
        use_reloader=debug
    )
