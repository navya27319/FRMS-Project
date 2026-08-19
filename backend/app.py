import os
import sys

# Ensure UTF-8 console output for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Put backend root in sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from flask import Flask, jsonify
from flask_cors import CORS
from backend.config import Config
from backend.models.entities import db
from backend.routes.auth_routes import auth_bp
from backend.routes.employee_routes import employee_bp
from backend.routes.flexi_routes import flexi_bp
from backend.routes.attendance_routes import attendance_bp
from backend.routes.gatepass_routes import gatepass_bp
from backend.routes.contractor_routes import contractor_bp
from backend.routes.compliance_routes import compliance_bp
from backend.routes.ai_routes import ai_bp
from backend.routes.reports_routes import reports_bp

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)
    db.init_app(app)

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(flexi_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(gatepass_bp)
    app.register_blueprint(contractor_bp)
    app.register_blueprint(compliance_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(reports_bp)

    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({
            'status': 'healthy',
            'service': 'MSIL Flexi Resource Management System (FRMS) API',
            'version': '2.0.0',
            'database': 'SQLite / MySQL Ready',
            'ml_models': 'Loaded'
        }), 200

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Resource not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({'error': 'Internal Server Error', 'details': str(error)}), 500

    return app

if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 5000))
    print(f"🚀 MSIL FRMS Backend running on http://127.0.0.1:{port}")
    app.run(host='127.0.0.1', port=port, debug=True)
