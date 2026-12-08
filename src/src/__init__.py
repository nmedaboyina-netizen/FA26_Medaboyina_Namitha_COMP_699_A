from pathlib import Path
from flask import Flask
from config import SECRET_KEY
from src.database.db import init_app, init_db
from src.routes.dashboard import bp as dashboard_bp
from src.routes.events import bp as events_bp
from src.routes.constraints import bp as constraints_bp
from src.routes.analysis import bp as analysis_bp
from src.routes.datasets import bp as datasets_bp
from src.routes.demo import bp as demo_bp

def create_app(test_config=None):
    root = Path(__file__).resolve().parent.parent
    app = Flask(__name__, template_folder=str(root / "templates"), static_folder=str(root / "static"))
    app.config.update(SECRET_KEY=SECRET_KEY, MAX_CONTENT_LENGTH=5 * 1024 * 1024)
    if test_config:
        app.config.update(test_config)
    init_app(app)
    with app.app_context():
        init_db()
    for bp in (dashboard_bp, events_bp, constraints_bp, analysis_bp, datasets_bp, demo_bp):
        app.register_blueprint(bp)
    return app
