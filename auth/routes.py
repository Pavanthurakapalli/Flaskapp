# auth/routes.py

from flask import request, jsonify
from . import auth
from db import db
from werkzeug.security import generate_password_hash, check_password_hash
from .models import User, TokenBlocklist
# --- NEW IMPORTS from the Flask-JWT-Extended library ---
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from .schemas import user_schema # <-- STEP 1: IMPORT your schema
from marshmallow import ValidationError
from celery_worker import send_welcome_email, send_password_reset_otp_email     
from datetime import datetime, timedelta



# --- YOUR CUSTOM 'token_required' DECORATOR IS NOW DELETED ---
# The library provides a more robust and secure implementation.


# --- ROUTES ---

@auth.route('/register', methods=['POST'])
def register():
    """Handles new user registration."""
    # This function does not need to be changed.
    data = request.get_json()
    if not data or not all(k in data for k in ("username", "email", "password")):
        return jsonify({'error': "Missing required fields"}), 400
    try:
        validated_data = user_schema.load(data)
    except ValidationError as err:
        return jsonify(err.messages), 400
    
    if User.query.filter_by(email=validated_data['email']).first():
        return jsonify({"error": "Email already registered"}), 409
    
    hashed_password = generate_password_hash(validated_data['password'])
    new_user = User(
        username = validated_data['username'],
        email = validated_data['email'],
        password = hashed_password
    )
    db.session.add(new_user)
    db.session.commit()

    send_welcome_email.delay(new_user.email, new_user.username)

    return jsonify({"message": "User registered successfully. A welcome email will be sent shortly",
                    "user": user_schema.dump(new_user)}), 201




@auth.route('/login', methods=['POST'])
def login():
    """
    Handles user login and issues a JWT using Flask-JWT-Extended.
    """
    data = request.get_json()
    if not data or not all(k in data for k in ("email", "password")):
        return jsonify({"error":"Missing email or password"}), 400
    user = User.query.filter_by(email=data['email']).first()
    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({"error": "Invalid credentials"}), 401
    
    # Create the token using the library.
    # The 'identity' is the data you want to store in the token (the user's ID).
    # The library automatically adds all necessary claims like 'iat', 'exp', and 'jti'.
    additional_claims = {"role": user.role}

    access_token = create_access_token(identity=str(user.id), additional_claims=additional_claims)


    
    return jsonify({
        "token": access_token,
        "message": f"User {user.username} logged in successfully!"
    })


@auth.route('/logout', methods=['POST'])
@jwt_required() # Use the decorator from the library
def logout():
    """
    Logs the user out by adding their token's JTI to the blocklist.
    """
    # The get_jwt() function gives us the whole decoded token payload.
    jwt_payload = get_jwt()
    jti = jwt_payload['jti']
    
    # Add the token's unique ID to the blocklist table
    db.session.add(TokenBlocklist(jti=jti))
    db.session.commit()
    
    return jsonify({"message": "Successfully logged out."}), 200


@auth.route('/forgot-password-otp', methods=['POST'])
def forgot_password_otp():

    data = request.get_json()
    if not data or 'email' not in data:
        return jsonify({"error": "Email required"}), 400
    
    user = User.query.filter_by(email = data['email']).first()

    if not user:
        return jsonify({"message": "If an account with that email exists, an OTP has been sent."}), 200
    
    plain_otp = send_password_reset_otp_email.delay(user.email).get()

    if plain_otp:

        user.otp_hash = generate_password_hash(plain_otp)

        user.otp_expiration = datetime.utcnow() + timedelta(minutes=10)
        db.session.commit()
    return jsonify({"message": "If an account with that email exists, an OTP has been sent."}), 200

@auth.route('/verify-otp', methods=['POST'])
def verify_otp():
    data = request.get_json()
    if not data or 'email' not in data or 'otp' not in data:
        return jsonify({"error": "email and OTP are required"}), 400
    
    user = User.query.filter_by(email=data['email']).first()

    if not user or not user.otp_hash or not user.otp_expiration:
        return jsonify({"error": "Invalid request or OTP expired"}), 401
    
    if datetime.utcnow() > user.otp_expiration:
        return jsonify({"error": "OTP has expired"}), 401
    
    if not check_password_hash(user.otp_hash, data['otp']):
        return jsonify({"error": "Invalid OTP"}), 401
    
    user.otp_hash = None
    user.otp_expiration = None
    db.session.commit()

    reset_token = create_access_token(
        identity= str(user.id),
        expires_delta= timedelta(minutes=5),
        additional_claims= {"purpose": "password-reset"}
    )

    return jsonify({"reset_token": reset_token}), 200

@auth.route('/reset-password-with-otp', methods=['POST'])
@jwt_required()
def reset_password_with_otp():
    
    claims = get_jwt()
    if claims.get("purpose") != "password-reset":
        return jsonify({"error": "Invalid token for this operation"}), 403
    
    data = request.get_json()
    if not data or 'password' not in data:
        return jsonify({"error": "New password is required"}), 400
    
    new_password = data['password']

    try:
        user_schema.load({"password": new_password}, partial = True)
    except ValidationError as err:
        return jsonify(err.messages), 400
    
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404
    
    user.password = generate_password_hash(new_password)
    db.session.commit()

    return jsonify({"message": "Password has been reset successfully. You can now log in."}), 200



