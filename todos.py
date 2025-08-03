from flask import Blueprint, request, jsonify
from models import Todo, db, User
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils import send_email

todos_bp = Blueprint('todos', __name__)

@todos_bp.route('/todos', methods=['GET'])
@jwt_required()
def get_todos():
    user_id = get_jwt_identity()
    todos = Todo.query.filter_by(user_id=user_id).all()
    return jsonify([{'id': t.id, 'title': t.title, 'completed': t.completed} for t in todos])

@todos_bp.route('/todos', methods=['POST'])
@jwt_required()
def create_todo():
    user_id = get_jwt_identity()
    data = request.json
    todo = Todo(title=data['title'], user_id=user_id)
    db.session.add(todo)
    db.session.commit()

    user = User.query.get(user_id)
    send_email(user.email, "New Todo Created", f"'{todo.title}' was added.")
    return jsonify(message="Todo created"), 201

@todos_bp.route('/todos/<int:id>', methods=['PUT'])
@jwt_required()
def update_todo(id):
    data = request.json
    todo = Todo.query.get(id)
    todo.title = data.get('title', todo.title)
    todo.completed = data.get('completed', todo.completed)
    db.session.commit()
    return jsonify(message="Todo updated")

@todos_bp.route('/todos/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_todo(id):
    Todo.query.filter_by(id=id).delete()
    db.session.commit()
    return jsonify(message="Todo deleted")
