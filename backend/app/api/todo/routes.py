from apiflask import APIBlueprint
from .controller import TodoController
from .service import TodoService
from .repository import TodoRepository
from .schemas import CreateTodoSchema, UpdateTodoSchema, TodoResponseSchema

todo_bp = APIBlueprint('todo', __name__, url_prefix='/api/todos', tag='Todos')

repository = TodoRepository()
service = TodoService(repository)
controller = TodoController(service)

create_schema = CreateTodoSchema()
update_schema = UpdateTodoSchema()
response_schema = TodoResponseSchema()

list_response_schema = TodoResponseSchema(many=True)

# Swagger: GET /api/todos
@todo_bp.get('')
@todo_bp.output(list_response_schema)
@todo_bp.doc(summary='Get all todos for current user', security='BearerAuth')
def get_todos():
    return controller.get_todos()

# Swagger: POST /api/todos
@todo_bp.post('')
@todo_bp.input(create_schema, arg_name='body')
@todo_bp.output(response_schema, status_code=201)
@todo_bp.doc(summary='Create a new todo', security='BearerAuth')
def create_todo(body):
    return controller.create_todo()

# Swagger: PUT /api/todos/<id>
@todo_bp.put('/<int:todo_id>')
@todo_bp.input(update_schema, arg_name='body')
@todo_bp.output(response_schema)
@todo_bp.doc(summary='Update a todo', security='BearerAuth')
def update_todo(todo_id: int, body):
    return controller.update_todo(todo_id)

# Swagger: DELETE /api/todos/<id>
@todo_bp.delete('/<int:todo_id>')
@todo_bp.doc(summary='Delete a todo', security='BearerAuth')
def delete_todo(todo_id: int):
    return controller.delete_todo(todo_id)
