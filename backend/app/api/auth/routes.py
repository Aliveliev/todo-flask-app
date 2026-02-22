from apiflask import APIBlueprint
from .controller import AuthController, register_schema, login_schema, token_response_schema
from .service import AuthService
from .repository import AuthRepository

auth_bp = APIBlueprint('auth', __name__, url_prefix='/api/auth', tag='Auth')

repository = AuthRepository()
service = AuthService(repository)
controller = AuthController(service)

# Swagger: POST /api/auth/register
@auth_bp.post('/register')
@auth_bp.input(register_schema, arg_name='body')
@auth_bp.output(token_response_schema, status_code=201)
@auth_bp.doc(summary='Register a new user')
def register(body):
    return controller.register()

# Swagger: POST /api/auth/login
@auth_bp.post('/login')
@auth_bp.input(login_schema, arg_name='body')
@auth_bp.output(token_response_schema)
@auth_bp.doc(summary='Login with email and password')
def login(body):
    return controller.login()

# Swagger: POST /api/auth/refresh
@auth_bp.post('/refresh')
@auth_bp.doc(summary='Refresh access token', security='BearerAuth')
def refresh():
    return controller.refresh()
