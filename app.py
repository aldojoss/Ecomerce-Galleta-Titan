import os
from pathlib import Path

from flask import Flask


def load_local_env():
    env_path = Path(".env")
    if not env_path.exists():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_local_env()

from controllers.home import home_bp

# Inicialización de la aplicación Flask
app = Flask(__name__)

# Llave secreta configurable para formularios, sesiones y futuras integraciones
app.secret_key = os.getenv("SECRET_KEY", "titan_secret_key_2026")

# Registro del Blueprint que contiene las rutas de la página principal y la API
app.register_blueprint(home_bp)

# Punto de entrada para arrancar el servidor local de desarrollo
if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "1") == "1"
    app.run(debug=debug_mode, port=int(os.getenv("PORT", 5000)), use_reloader=False)
