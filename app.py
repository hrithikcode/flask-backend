from flask import Flask
from models import db
from config import Config
from auth import auth_bp, oauth
from todos import todos_bp
from utils import mail

from flask_cors import CORS
from flask_jwt_extended import JWTManager

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
mail.init_app(app)
oauth.init_app(app)
JWTManager(app)
CORS(app)

app.register_blueprint(auth_bp)
app.register_blueprint(todos_bp)

@app.route('/')
def index():
    return {"message": "API is running"}

if __name__ == '__main__':
    app.run(debug=True)
