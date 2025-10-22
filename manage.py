import click
from flask.cli import FlaskGroup

from app import create_app
from db import db
from auth.models import User, TokenBlocklist

cli = FlaskGroup(create_app=create_app)

@cli.command("create-admin")
@click.argument("email")
def create_admin(email):

    user = User.query.filter_by(email=email).first()

    if not user:
        print(f"Error: user with '{email}' email not found")
        return
    
    if user.role=='admin':
        print(f"user '{user.username}' is already an admin")
        return
    
    user.role='admin'
    db.session.commit()
    print(f"Success! User {user.username} with email {user.email} has been promoted to admin")

if __name__=='__main__':
    cli()