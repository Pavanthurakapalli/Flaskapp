# app.py

import os
from flask import Flask
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager # Import JWTManager

from auth import auth as auth_blueprint
from users import users as users_blueprint
from todos import todos as todos_blueprint
from db import db
from auth.models import User, TokenBlocklist # Import TokenBlocklist



def create_app():

    app = Flask(__name__)

    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'a-default-secret-key-for-dev'
    app.config['JWT_SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'a-default-secret-key-for-dev'

    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:root@host.docker.internal/registration_details'

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False



    # --- Initialize Extensions ---
    db.init_app(app)
    Migrate(app, db)
    # Initialize JWTManager
    jwt = JWTManager(app)

    # --- Configure JWT Blocklisting ---
    # This callback function checks if a token has been revoked.
    @jwt.token_in_blocklist_loader
    def check_if_token_in_blocklist(jwt_header, jwt_payload):
        jti = jwt_payload["jti"]
        token = TokenBlocklist.query.filter_by(jti=jti).first()
        # Return True if the token is found in the blocklist
        return token is not None

    # --- Register Blueprints ---
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    app.register_blueprint(users_blueprint, url_prefix='/users')
    app.register_blueprint(todos_blueprint)
    
    return app

