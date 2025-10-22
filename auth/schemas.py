from marshmallow import Schema, fields, validate, ValidationError

class UserSchema(Schema):

    id = fields.Int(dump_only=True)
    username = fields.Str(required = True, validate=validate.Length(min=5, max=100))
    email = fields.Email(required = True)
    role = fields.Str(dump_only=True)

    password = fields.Str(
        required = True,
        load_only = True,
        validate = validate.Length(min=8, error="password must me atleast 8 characters long.")
    )

user_schema = UserSchema()
users_schema = UserSchema(many=True)