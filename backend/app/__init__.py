from apiflask import APIFlask
from flask import jsonify
from flask_jwt_extended import JWTManager
from flask_jwt_extended.exceptions import JWTExtendedException
from jwt.exceptions import PyJWTError
from app.config import config
from app.extensions import db, migrate, jwt, cors
from app.exceptions import AppException


def create_app(config_name: str = 'default') -> APIFlask:
    app = APIFlask(__name__, title='Todo API', version='1.0.0')
    # Додаємо схему авторизації для Swagger UI
    app.security_schemes = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }
    app.config['SPEC_FORMAT'] = 'json'
    app.config['AUTO_SERVERS'] = False
    app.config.from_object(config[config_name])

    initialize_extensions(app)
    register_blueprints(app)
    register_error_handlers(app)

    return app


def initialize_extensions(app: APIFlask) -> None:
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": "*"}},
        supports_credentials=True,
        allow_headers=['Content-Type', 'Authorization'],
        methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS']
    )


def register_blueprints(app: APIFlask) -> None:
    from app.api.auth import auth_bp
    from app.api.todo import todo_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(todo_bp)


def register_error_handlers(app: APIFlask) -> None:
    @app.errorhandler(AppException)
    def handle_app_exception(error: AppException):
        return jsonify(error.to_dict()), error.status_code

    @app.errorhandler(JWTExtendedException)
    def handle_jwt_exception(error):
        return jsonify({'error': str(error)}), 401

    @app.errorhandler(PyJWTError)
    def handle_pyjwt_error(error):
        return jsonify({'error': 'Invalid or expired token'}), 401

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({'error': 'Endpoint not found'}), 404

    @app.errorhandler(500)
    def handle_internal_error(error):
        app.logger.error(f'Server Error: {error}')
        return jsonify({'error': 'Internal server error'}), 500

    @app.errorhandler(422)
    def handle_unprocessable_entity(error):
        return jsonify({'error': 'Unprocessable entity', 'message': str(error)}), 422

    # JWT callbacks — повертаємо 401 замість 422
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({'error': 'Invalid token', 'message': error}), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token has expired'}), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({'error': 'Authorization token is missing'}), 401
