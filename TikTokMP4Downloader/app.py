from flask import Flask
import database
from routes.main_routes import main_bp
from routes.admin_routes import admin_bp

app = Flask(__name__)
app.register_blueprint(main_bp)
app.register_blueprint(admin_bp)

if __name__ == '__main__':
    database.init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)