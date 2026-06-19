# Galleta Titan

Pagina web comercial para la presentacion de Galleta Titan, snack funcional a base de avena, banano, mani y linaza.

## Ejecutar local

```powershell
pip install -r requirements.txt
python app.py
```

Luego abrir `http://127.0.0.1:5000`.

## Desplegar en Render

Crear un Web Service conectado al repositorio:

```text
https://github.com/aldojoss/Ecomerce-Galleta-Titan
```

Usar:

```text
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app
Branch: main
```

El archivo `render.yaml` ya incluye la configuracion para Blueprint.
