from flask import Blueprint, request, jsonify
from models import User, db
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash, check_password_hash
from authlib.integrations.flask_client import OAuth
import os

auth_bp = Blueprint('auth', __name__)
oauth = OAuth()
google = oauth.register(
    name='google',
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    access_token_url='https://oauth2.googleapis.com/token',
    access_token_params=None,
    authorize_url='https://accounts.google.com/o/oauth2/auth',
    authorize_params={'access_type': 'offline'},
    api_base_url='https://www.googleapis.com/oauth2/v2/',
    client_kwargs={'scope': 'openid email profile'}
)

@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.json
    hashed = generate_password_hash(data['password'])
    user = User(email=data['email'], password=hashed)
    db.session.add(user)
    db.session.commit()
    return jsonify(message="User created"), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(email=data['email']).first()
    if user and check_password_hash(user.password, data['password']):
        token = create_access_token(identity=user.id)
        return jsonify(access_token=token)
    return jsonify(message="Invalid credentials"), 401

@auth_bp.route('/google-login')
def google_login():
    redirect_uri = os.getenv("FRONTEND_URL") + "/google-auth-callback"
    return google.authorize_redirect(redirect_uri)

@auth_bp.route('/google-auth-callback')
def google_callback():
    token = google.authorize_access_token()
    resp = google.get('userinfo')
    email = resp.json()['email']
    user = User.query.filter_by(email=email).first()
    if not user:
        user = User(email=email)
        db.session.add(user)
        db.session.commit()
    access_token = create_access_token(identity=user.id)
    return jsonify(access_token=access_token)
