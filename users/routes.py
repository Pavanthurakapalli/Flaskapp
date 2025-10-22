from flask import request ,jsonify
from . import users
from db import db
from functools import wraps
from auth.models import User
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request, jwt_required
from auth.schemas import user_schema, users_schema # <-- STEP 1: IMPORT your schema
from marshmallow import ValidationError

def admin_required():
    """
    A custom decorator that verifies the user has an 'admin' role.
    """
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            
            claims = get_jwt()
            if claims.get("role") == "admin":
                return fn(*args, **kwargs) # If yes, proceed with the original function
            else:
                # If the role is not 'admin', deny access
                return jsonify(message="Admins only! Access forbidden."), 403 # 403 = Forbidden
        return decorator
    return wrapper



@users.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({"message": "user not found!"}), 404
    
    return jsonify(user_schema.dump(user))

@users.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({"message": "user not found"}), 404
    
    data = request.get_json()
    try:
        validated_data = user_schema.load(data, partial=True)
    except ValidationError as err:
        return jsonify(err.messages), 400
    
    new_username = validated_data.get('username')

    

    if new_username and User.query.filter(User.id != current_user_id, User.username == new_username).first():
        return jsonify ({"message": "username is already taken"}), 409
    
    if new_username:
        user.username = new_username
        db.session.commit()

    return jsonify ({"message": "username successfully updated", "User": user_schema.dump(user) })

@users.route('/profile', methods=['DELETE'])
@jwt_required() 
def delete_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404
    
    db.session.delete(user)
    db.session.commit()

    return jsonify({"message": f"User {user.username} has been successfully deleted."})


@users.route('/all', methods=['GET'])
@admin_required()
def get_all_users():
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    paginated_users = User.query.paginate(page = page, per_page=per_page, error_out=False)

    users = paginated_users.items

    return jsonify({
        'users': users_schema.dump(users),
        'total_users': paginated_users.total,
        'current_page': paginated_users.page,
        'total_pages': paginated_users.pages
    })
