# extensions.py
# This file initializes extensions to prevent circular imports.

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
