from flask import request, jsonify
from . import todos
from db import db
from auth.models import User, Todo
from flask_jwt_extended import jwt_required, get_jwt_identity

@todos.route('/todos', methods=['POST'])
@jwt_required()
def create_todo():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    if not user:
        return jsonify({"message": "usernot found"}), 404
    data = request.get_json()
    text = data.get('text')
    if not text:
        return jsonify({"error": "Todo text is required"}), 400
    completed_status = data.get('completed', False)
    new_todo = Todo(text=text, user_id=user.id, completed=completed_status)
    db.session.add(new_todo)
    db.session.commit()

    return jsonify({"message": "Todo created successfully",
                    "todo": new_todo.id, "text": new_todo.text, "completed": new_todo.completed}), 201

@todos.route('/todos', methods=['GET'])
@jwt_required()
def get_todos():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    if not user:
        return jsonify({"message": "user not found"}), 404
    todo_list = [{"id": todo.id, "text": todo.text, "completed": todo.completed} for todo in user.todos]
    return jsonify(todo_list)

@todos.route('/todos/<int:todo_id>', methods=['PUT'])
@jwt_required()
def update_todo(todo_id):
    current_user_id = get_jwt_identity()
    todo = Todo.query.get(todo_id)
    if not todo:
        return jsonify({"error": "Todo not found"}), 404
    if str(todo.user_id) != current_user_id:
        return jsonify({"error": "unauthorized"}), 403
    
    data = request.get_json()
    if 'text' in data:
        todo.text = data['text']
    if 'completed' in data:
        todo.text = data['completed']
    db.session.commit()
    return jsonify({"message": "Todo updated successfully"})

    






    
