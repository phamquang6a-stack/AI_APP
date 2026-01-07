from flask import Flask
from facebook.webhook import register_webhook
from web.routes import register_dashboard

def create_app():
    app = Flask(__name__)

    register_webhook(app)
    register_dashboard(app)

    return app
