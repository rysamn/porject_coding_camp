import os
from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS
from extensions import db
from routes.zakat_penghasilan_routes import zakat_bp

load_dotenv()

def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("DATABASE_URL belum terbaca dari .env atau environment.")

    CORS(app)
    db.init_app(app)
    app.register_blueprint(zakat_bp)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)