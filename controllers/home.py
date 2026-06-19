from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
import os
import sqlite3

from flask import Blueprint, jsonify, render_template, request


home_bp = Blueprint("home", __name__)


PRODUCT = {
    "name": "Galleta Titán",
    "tagline": "Energía de jornada, sin pesadez.",
    "summary": (
        "Snack funcional a base de avena, banano, mantequilla de maní y linaza "
        "para el consumidor joven de Managua."
    ),
    "price_unit": 25,
    "price_pack": 115,
    "price_box": 275,
    "currency": "NIO",
    "min_order": 1,
    "logo": "img/titan-logo.png",
    "hero_image": "img/titan-cookie-cutout.png",
    "preview_image": "img/titan-cookie-cutout.png",
    "gallery": [
        {
            "image": "img/titan-cookie-cutout.png",
            "label": "Textura real",
            "text": "Prototipo horneado con avena visible y acabado artesanal.",
        },
        {
            "image": "img/titan-cookie-packed-hand.jpeg",
            "label": "Empaque piloto",
            "text": "Bolsa transparente para mostrar el producto en punto de venta.",
        },
        {
            "image": "img/titan-cookie-scale.jpeg",
            "label": "Validación inicial",
            "text": "La prueba marcó 73 g; la versión comercial se ajusta a 55 g.",
        },
        {
            "image": "img/titan-cookie-tray.jpeg",
            "label": "Prueba de horneado",
            "text": "Lote piloto usado para corregir tamaño, grosor y merma.",
        },
    ],
    "target": "Jóvenes de 20 a 34 años del área urbana de Managua",
    "positioning": (
        "Una alternativa práctica entre las galletas tradicionales de bajo aporte "
        "nutricional y los productos funcionales importados de mayor costo."
    ),
    "proof_points": [
        {
            "label": "Canal universitario",
            "text": "El lanzamiento prioriza cafetines, quioscos y puntos de paso diario.",
        },
        {
            "label": "Compra rapida",
            "text": "La venta se gana con producto visible junto a caja, vitrinas y mostradores.",
        },
        {
            "label": "Contenido social",
            "text": "La publicidad digital se mueve con videos cortos, UGC y activaciones.",
        },
    ],
    "benefits": [
        {
            "icon": "bi-lightning-charge",
            "title": "Energía gradual",
            "text": "Avena, banano y grasas de maní para acompañar jornadas académicas o laborales.",
        },
        {
            "icon": "bi-cup-hot",
            "title": "Saciedad real",
            "text": "Ingredientes reconocibles asociados a una sensación de llenura sin promesas médicas.",
        },
        {
            "icon": "bi-wallet2",
            "title": "Accesible",
            "text": "Precio directo de lanzamiento en C$25, claro y facil de comunicar.",
        },
        {
            "icon": "bi-bag-check",
            "title": "Portátil",
            "text": "Presentación individual en bolsa transparente para mochila, bolso o mostrador.",
        },
    ],
    "about": {
        "history": (
            "Galleta Titán es una propuesta local nacida para comercializar un snack "
            "funcional, práctico y accesible en puntos de alto movimiento universitario "
            "y laboral de Managua."
        ),
        "mission": (
            "Ofrecer galletas funcionales de avena con ingredientes reconocibles, "
            "precio claro y atención cercana para quienes necesitan energía durante su jornada."
        ),
        "vision": (
            "Convertirse en una marca local referente de snacks prácticos, confiables "
            "y fáciles de comprar en universidades, oficinas y comercios de conveniencia."
        ),
        "values": [
            "Calidad artesanal",
            "Transparencia en ingredientes",
            "Atención rápida",
            "Innovación local",
        ],
        "differentiators": [
            "Receta con avena, banano, maní y linaza.",
            "Precio directo y fácil de recordar.",
            "Producto real validado antes de escalar.",
            "Enfoque en compra rápida y recompra semanal.",
        ],
    },
    "prototypes": [
        {
            "id": "galleta-titan-original",
            "name": "Galleta Titán Original",
            "tag": "Prototipo real",
            "accent": "Avena, banano, mantequilla de maní y linaza",
            "text": "La única galleta disponible por ahora: una receta funcional, saciante y práctica para validar compra real antes de escalar.",
            "color": "#0c4f9d",
            "image": "img/titan-cookie-hand.jpeg",
        },
    ],
    "catalog": [
        {
            "id": "galleta-titan-original",
            "name": "Galleta Titán Original",
            "category": "Snack funcional",
            "price": "C$25 unidad",
            "availability": "Disponible en preventa",
            "image": "img/titan-cookie-cutout.png",
            "description": (
                "Galleta artesanal de avena con banano, mantequilla de maní y linaza. "
                "Diseñada para consumo individual y venta en puntos de paso rápido."
            ),
            "details": [
                "Peso piloto: 73 g; versión comercial proyectada: 55 g.",
                "Empaque piloto transparente individual.",
                "Producto sin promesas médicas: comunica saciedad, practicidad y energía gradual.",
            ],
            "benefits": [
                "Portátil para clases, oficina o recorridos diarios.",
                "Ingredientes visibles y reconocibles.",
                "Precio accesible para compra rápida.",
            ],
            "related": ["Combo con café o jugo", "Pack semanal de 5 unidades"],
        }
    ],
    "channels": [
        "RUSB como canal directo de validación",
        "Cafetines y quioscos universitarios",
        "Pulperías cercanas al recorrido diario",
        "Tiendas de conveniencia como segunda etapa",
    ],
    "promotions": [
        "Combo universitario/oficinista: Galleta + café o jugo",
        "Paquete semanal de 3 a 5 unidades",
        "Muestras gratis por introducción",
    ],
    "offers": [
        {
            "name": "Combo de jornada",
            "tag": "Oferta de lanzamiento",
            "text": "Galleta Titán + café o jugo para resolver hambre y energía en una sola compra.",
            "cta": "Consultar combo",
        },
        {
            "name": "Pack semanal",
            "tag": "Ahorro por volumen",
            "text": "Reserva 5 unidades para la semana y recógelas en punto acordado.",
            "cta": "Armar pack",
        },
        {
            "name": "Muestra piloto",
            "tag": "Activación",
            "text": "Degustaciones en puntos seleccionados para dar a conocer sabor y textura.",
            "cta": "Ver activaciones",
        },
    ],
    "purchase_steps": [
        {
            "title": "Elegí cantidad",
            "text": "Seleccioná unidades sueltas, pack de 5 o caja de 12 según tu necesidad.",
        },
        {
            "title": "Definí entrega",
            "text": "Escogé cafetín, pulpería, centro de trabajo o delivery por WhatsApp.",
        },
        {
            "title": "Confirmá pago",
            "text": "Podés pagar en efectivo, transferencia, billetera móvil o tarjeta.",
        },
    ],
    "payment_methods": [
        "Efectivo contra entrega",
        "Transferencia bancaria",
        "Tarjeta de crédito o débito",
        "Billetera móvil o enlace de pago",
    ],
    "delivery": [
        "Cobertura inicial: Managua urbana y puntos universitarios seleccionados.",
        "Retiro piloto: RUSB, cafetines aliados o punto acordado por WhatsApp.",
        "Tiempo estimado: entrega o retiro coordinado en el mismo día o siguiente jornada.",
        "Costo de envío: se confirma según zona antes de finalizar el pedido.",
    ],
    "trust_points": [
        {
            "title": "Producto en etapa piloto",
            "text": "Los testimonios se publicarán únicamente cuando exista validación documentada con clientes reales.",
            "icon": "bi-clipboard2-check",
        },
        {
            "title": "Prototipo real visible",
            "text": "Las fotos usadas corresponden al prototipo físico disponible, con textura, peso y empaque piloto.",
            "icon": "bi-camera",
        },
        {
            "title": "Preventa trazable",
            "text": "Los pedidos anticipados se registran con código, cantidad, canal y total estimado para seguimiento.",
            "icon": "bi-receipt",
        },
    ],
    "faqs": [
        {
            "question": "¿Cómo hago un pedido?",
            "answer": "Completá el formulario de preventa, elegí cantidad, entrega y método de pago. Luego se confirma por WhatsApp.",
        },
        {
            "question": "¿Cuánto cuesta la entrega?",
            "answer": "El costo depende de la zona. Para retiro en punto acordado no se cobra envío.",
        },
        {
            "question": "¿Qué métodos de pago aceptan?",
            "answer": "Efectivo, transferencia bancaria, tarjeta, billetera móvil o enlace de pago según disponibilidad.",
        },
        {
            "question": "¿Hay cambios o devoluciones?",
            "answer": "Si el pedido llega en mal estado o no corresponde a lo solicitado, se revisa el caso y se repone o ajusta.",
        },
        {
            "question": "¿La galleta tiene garantía?",
            "answer": "Se garantiza entrega en buen estado, empaque cerrado y producto correspondiente al pedido confirmado.",
        },
    ],
    "policies": [
        {
            "title": "Privacidad",
            "text": "Los datos de preventa y contacto se usan únicamente para registrar, confirmar y dar seguimiento.",
        },
        {
            "title": "Cambios y devoluciones",
            "text": "Se atienden reclamos por producto dañado, entrega incorrecta o diferencias con el pedido confirmado.",
        },
        {
            "title": "Condiciones de pago",
            "text": "El pedido se confirma con método de pago acordado. No se solicitan datos sensibles de tarjeta en la página.",
        },
        {
            "title": "Seguridad",
            "text": "La preventa guarda la información necesaria para contacto y entrega; no publica datos personales.",
        },
    ],
    "contact": {
        "phone": "+505 5101-9373",
        "whatsapp": "https://wa.me/50551019373",
        "email": "contacto@galletatitan.com",
        "address": "Managua, Nicaragua · Punto piloto RUSB",
        "hours": "Lunes a viernes · 8:00 a.m. - 5:00 p.m.",
        "map_query": "Recinto Universitario Simon Bolivar Managua Nicaragua",
    },
    "launch_highlights": [
        {"value": "RUSB", "label": "punto piloto de lanzamiento"},
        {"value": "POP", "label": "venta impulsada junto a caja"},
        {"value": "Combo", "label": "galleta con cafe o jugo"},
        {"value": "Pack", "label": "preventa semanal por WhatsApp"},
    ],
    "place_strategy": [
        {
            "title": "Canal directo de validación",
            "place": "Recinto Universitario Simón Bolívar",
            "text": "Prueba piloto en el RUSB para validar sabor, empaque, precio y rotación antes de escalar.",
            "metric": "Piloto controlado de marca",
        },
        {
            "title": "Canal corto indirecto",
            "place": "Cafetines, quioscos y pulperías",
            "text": "Cobertura donde el consumidor ya compra snacks por impulso durante clases, trabajo o cerca de casa.",
            "metric": "Ruta física de alta frecuencia",
        },
        {
            "title": "Canal digital de apoyo",
            "place": "WhatsApp Business",
            "text": "No será eje de ventas; funcionará para preórdenes, paquetes semanales y avisos de disponibilidad.",
            "metric": "Preórdenes y recompra",
        },
    ],
    "promo_strategy": [
        {
            "title": "Combos universitarios",
            "badge": "Combo",
            "meter": 78,
            "text": "Galleta Titán + café o jugo a precio especial para resolver hambre y energía en una sola compra.",
        },
        {
            "title": "Paquetes semanales",
            "badge": "Pack",
            "meter": 62,
            "text": "Promoción de volumen para 3 a 5 unidades, ideal para recompra y pedidos por WhatsApp.",
        },
        {
            "title": "Sampling agresivo",
            "badge": "Muestra",
            "meter": 50,
            "text": "Muestras gratis en universidades y pulperías seleccionadas para romper la barrera de producto nuevo.",
        },
    ],
    "digital_strategy": [
        {
            "platform": "TikTok",
            "metric": "Video",
            "format": "UGC, Spark Ads y microinfluencers locales",
            "idea": "Videos del cansancio de las 3:00 p.m., hambre antes del examen y rescate con Galleta Titán.",
        },
        {
            "platform": "Instagram",
            "metric": "Reels",
            "format": "Reels menores a 15 segundos y Stories interactivas",
            "idea": "Stickers de ubicación, rutas hacia puntos de venta y contenido del prototipo real.",
        },
        {
            "platform": "WhatsApp",
            "metric": "Estados",
            "format": "Estados, grupos de clase y lista de difusión",
            "idea": "Avisos de disponibilidad, paquetes semanales y preventas para recoger entre clases.",
        },
    ],
    "funnel": [
        {
            "stage": "Atracción",
            "title": "Curiosidad visual",
            "text": "Videos tendencia con empaque Ocean Breeze y situaciones reales de hambre o cansancio.",
        },
        {
            "stage": "Consideración",
            "title": "Valor funcional",
            "text": "Contenido breve sobre avena, betaglucanos, saciedad y energía sin mensajes médicos exagerados.",
        },
        {
            "stage": "Conversión",
            "title": "Canje en punto físico",
            "text": "Cupones digitales o capturas para reclamar combos universitarios en cafetines.",
        },
    ],
    "pop_materials": [
        {
            "name": "Display box",
            "location": "Junto a caja registradora",
            "text": "Exhibidor compacto de 20x20 cm con cabezal alto, producto vertical y precio directo.",
        },
        {
            "name": "Afiches compactos",
            "location": "Pulperías y vitrinas",
            "text": "Imagen de galleta con café o bebida, poco texto y enfoque visual en el combo.",
        },
        {
            "name": "Stopper rompe tráfico",
            "location": "Estantes y pasillos",
            "text": "Mensaje inmediato: Energía y Saciedad por solo C$25.",
        },
    ],
    "copy_pillars": [
        {
            "title": "Rendimiento y saciedad",
            "copy": "Que el hambre no te saque de clase.",
        },
        {
            "title": "Economía inteligente",
            "copy": "Más valor que un snack cualquiera, sin romper tu presupuesto.",
        },
        {
            "title": "Conveniencia práctica",
            "copy": "Abrí, mordé y seguí tu jornada.",
        },
    ],
}


class PreorderStore:
    """Persist form submissions in SQL Server or MongoDB when configured, otherwise in SQLite."""

    def __init__(self):
        self.backend = "sqlite"
        self.collection = None
        self.contact_collection = None
        self.sqlserver_connection_string = None
        self.sqlite_path = Path(os.getenv("TITAN_SQLITE_PATH", "data/preorders.db"))
        self._connect_sqlserver()
        if self.sqlserver_connection_string is None:
            self._connect_mongo()
        if self.sqlserver_connection_string is None and self.collection is None:
            self._init_sqlite()

    def _build_sqlserver_connection_string(self):
        connection_string = os.getenv("SQLSERVER_CONNECTION_STRING")
        if connection_string:
            return connection_string

        server = os.getenv("SQLSERVER_SERVER")
        database = os.getenv("SQLSERVER_DATABASE")
        if not server or not database:
            return None

        driver = os.getenv("SQLSERVER_DRIVER", "ODBC Driver 17 for SQL Server")
        trust_certificate = os.getenv("SQLSERVER_TRUST_CERTIFICATE", "yes")
        parts = [
            f"DRIVER={{{driver}}}",
            f"SERVER={server}",
            f"DATABASE={database}",
            f"TrustServerCertificate={trust_certificate}",
        ]

        username = os.getenv("SQLSERVER_USER")
        password = os.getenv("SQLSERVER_PASSWORD")
        if username and password:
            parts.extend([f"UID={username}", f"PWD={password}"])
        else:
            parts.append("Trusted_Connection=yes")

        return ";".join(parts)

    def _connect_sqlserver(self):
        connection_string = self._build_sqlserver_connection_string()
        if not connection_string:
            return

        try:
            import pyodbc

            with pyodbc.connect(connection_string, timeout=3) as conn:
                self._init_sqlserver(conn)
            self.sqlserver_connection_string = connection_string
            self.backend = "sqlserver"
        except Exception:
            self.sqlserver_connection_string = None
            self.backend = "sqlite"

    def _init_sqlserver(self, conn):
        conn.execute(
            """
            IF OBJECT_ID('dbo.preorders', 'U') IS NULL
            BEGIN
                CREATE TABLE dbo.preorders (
                    order_id NVARCHAR(32) NOT NULL PRIMARY KEY,
                    created_at NVARCHAR(40) NOT NULL,
                    customer_name NVARCHAR(160) NOT NULL,
                    phone NVARCHAR(40) NOT NULL,
                    email NVARCHAR(160) NULL,
                    product_id NVARCHAR(80) NOT NULL,
                    product_name NVARCHAR(120) NOT NULL,
                    quantity INT NOT NULL,
                    channel NVARCHAR(120) NULL,
                    payment_method NVARCHAR(80) NULL,
                    notes NVARCHAR(MAX) NULL,
                    estimated_total DECIMAL(10, 2) NOT NULL
                );
            END

            IF OBJECT_ID('dbo.contact_messages', 'U') IS NULL
            BEGIN
                CREATE TABLE dbo.contact_messages (
                    message_id NVARCHAR(32) NOT NULL PRIMARY KEY,
                    created_at NVARCHAR(40) NOT NULL,
                    contact_name NVARCHAR(160) NOT NULL,
                    contact_channel NVARCHAR(160) NOT NULL,
                    message NVARCHAR(MAX) NOT NULL
                );
            END
            """
        )
        conn.commit()

    def _connect_mongo(self):
        mongo_uri = os.getenv("MONGO_URI")
        if not mongo_uri:
            return

        try:
            from pymongo import MongoClient

            client = MongoClient(mongo_uri, serverSelectionTimeoutMS=1500)
            client.admin.command("ping")
            db_name = os.getenv("MONGO_DB", "titan_market")
            self.collection = client[db_name]["preorders"]
            self.contact_collection = client[db_name]["contact_messages"]
            self.backend = "mongo"
        except Exception:
            self.collection = None
            self.contact_collection = None
            self.backend = "sqlite"

    def _init_sqlite(self):
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.sqlite_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS preorders (
                    order_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    customer_name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    email TEXT,
                    product_id TEXT NOT NULL,
                    product_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    channel TEXT,
                    payment_method TEXT,
                    notes TEXT,
                    estimated_total REAL NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS contact_messages (
                    message_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    contact_name TEXT NOT NULL,
                    contact_channel TEXT NOT NULL,
                    message TEXT NOT NULL
                )
                """
            )

    def create(self, record):
        if self.sqlserver_connection_string is not None:
            self._create_sqlserver(record)
            return record

        if self.collection is not None:
            self.collection.insert_one(record.copy())
            return record

        with sqlite3.connect(self.sqlite_path) as conn:
            conn.execute(
                """
                INSERT INTO preorders (
                    order_id, created_at, customer_name, phone, email, product_id,
                    product_name, quantity, channel, payment_method, notes,
                    estimated_total
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["order_id"],
                    record["created_at"],
                    record["customer_name"],
                    record["phone"],
                    record.get("email", ""),
                    record["product_id"],
                    record["product_name"],
                    record["quantity"],
                    record.get("channel", ""),
                    record.get("payment_method", ""),
                    record.get("notes", ""),
                    record["estimated_total"],
                ),
            )
        return record

    def _create_sqlserver(self, record):
        import pyodbc

        with pyodbc.connect(self.sqlserver_connection_string, timeout=3) as conn:
            conn.execute(
                """
                INSERT INTO dbo.preorders (
                    order_id, created_at, customer_name, phone, email, product_id,
                    product_name, quantity, channel, payment_method, notes,
                    estimated_total
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["order_id"],
                    record["created_at"],
                    record["customer_name"],
                    record["phone"],
                    record.get("email", ""),
                    record["product_id"],
                    record["product_name"],
                    record["quantity"],
                    record.get("channel", ""),
                    record.get("payment_method", ""),
                    record.get("notes", ""),
                    record["estimated_total"],
                ),
            )
            conn.commit()

    def create_contact(self, record):
        if self.sqlserver_connection_string is not None:
            self._create_contact_sqlserver(record)
            return record

        if self.contact_collection is not None:
            self.contact_collection.insert_one(record.copy())
            return record

        with sqlite3.connect(self.sqlite_path) as conn:
            conn.execute(
                """
                INSERT INTO contact_messages (
                    message_id, created_at, contact_name, contact_channel, message
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    record["message_id"],
                    record["created_at"],
                    record["contact_name"],
                    record["contact_channel"],
                    record["message"],
                ),
            )
        return record

    def _create_contact_sqlserver(self, record):
        import pyodbc

        with pyodbc.connect(self.sqlserver_connection_string, timeout=3) as conn:
            conn.execute(
                """
                INSERT INTO dbo.contact_messages (
                    message_id, created_at, contact_name, contact_channel, message
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    record["message_id"],
                    record["created_at"],
                    record["contact_name"],
                    record["contact_channel"],
                    record["message"],
                ),
            )
            conn.commit()

    def list_recent(self, limit=30):
        if self.sqlserver_connection_string is not None:
            return self._list_recent_sqlserver(limit)

        if self.collection is not None:
            docs = (
                self.collection.find({}, {"_id": 0})
                .sort("created_at", -1)
                .limit(int(limit))
            )
            return list(docs)

        with sqlite3.connect(self.sqlite_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT * FROM preorders
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (int(limit),),
            ).fetchall()
        return [dict(row) for row in rows]

    def _list_recent_sqlserver(self, limit):
        import pyodbc

        with pyodbc.connect(self.sqlserver_connection_string, timeout=3) as conn:
            cursor = conn.execute(
                f"""
                SELECT TOP {int(limit)}
                    order_id, created_at, customer_name, phone, email, product_id,
                    product_name, quantity, channel, payment_method, notes,
                    CAST(estimated_total AS FLOAT) AS estimated_total
                FROM dbo.preorders
                ORDER BY created_at DESC
                """
            )
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def list_recent_contacts(self, limit=30):
        if self.sqlserver_connection_string is not None:
            return self._list_recent_contacts_sqlserver(limit)

        if self.contact_collection is not None:
            docs = (
                self.contact_collection.find({}, {"_id": 0})
                .sort("created_at", -1)
                .limit(int(limit))
            )
            return list(docs)

        with sqlite3.connect(self.sqlite_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT * FROM contact_messages
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (int(limit),),
            ).fetchall()
        return [dict(row) for row in rows]

    def _list_recent_contacts_sqlserver(self, limit):
        import pyodbc

        with pyodbc.connect(self.sqlserver_connection_string, timeout=3) as conn:
            cursor = conn.execute(
                f"""
                SELECT TOP {int(limit)}
                    message_id, created_at, contact_name, contact_channel, message
                FROM dbo.contact_messages
                ORDER BY created_at DESC
                """
            )
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]


store = PreorderStore()


def _prototype_by_id(prototype_id):
    return next(
        (item for item in PRODUCT["prototypes"] if item["id"] == prototype_id),
        PRODUCT["prototypes"][0],
    )


def _estimate_total(quantity):
    boxes = quantity // 12
    remainder = quantity % 12
    packs = remainder // 5
    singles = remainder % 5
    total = boxes * PRODUCT["price_box"] + packs * PRODUCT["price_pack"] + singles * PRODUCT["price_unit"]
    return {
        "boxes": boxes,
        "packs": packs,
        "singles": singles,
        "total": round(total, 2),
    }


@home_bp.route("/")
@home_bp.route("/inicio")
def index():
    return render_template("index.html", product=PRODUCT, storage_backend=store.backend)


@home_bp.route("/healthz")
def healthz():
    return jsonify({"status": "ok", "storage": store.backend})


@home_bp.route("/descripcion")
def descripcion():
    return render_template(
        "index.html",
        product=PRODUCT,
        storage_backend=store.backend,
        scroll_to="descripcion",
    )


@home_bp.route("/cotizar", methods=["POST"])
def cotizar():
    data = request.get_json(silent=True) or request.form

    try:
        quantity = int(data.get("cantidad", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "La cantidad debe ser un número válido."}), 400

    if quantity < PRODUCT["min_order"]:
        return jsonify({"error": "La cantidad mínima es de 1 unidad."}), 400

    prototype = _prototype_by_id(data.get("producto", ""))
    estimate = _estimate_total(quantity)

    return jsonify(
        {
            "quantity": quantity,
            "product_id": prototype["id"],
            "product_name": prototype["name"],
            "boxes": estimate["boxes"],
            "packs": estimate["packs"],
            "singles": estimate["singles"],
            "total": estimate["total"],
            "currency": PRODUCT["currency"],
            "formatted_total": f"C${estimate['total']:.2f}",
        }
    )


@home_bp.route("/preordenar", methods=["POST"])
def preordenar():
    data = request.get_json(silent=True) or request.form

    customer_name = (data.get("customer_name") or "").strip()
    phone = (data.get("phone") or "").strip()
    email = (data.get("email") or "").strip()
    channel = (data.get("channel") or "").strip()
    payment_method = (data.get("payment_method") or "").strip()
    notes = (data.get("notes") or "").strip()
    product_id = (data.get("product_id") or "").strip()

    try:
        quantity = int(data.get("quantity", 0))
    except (TypeError, ValueError):
        quantity = 0

    errors = []
    if len(customer_name) < 3:
        errors.append("Escribe tu nombre completo.")
    if len(phone) < 8:
        errors.append("Agrega un número de teléfono válido.")
    if quantity < PRODUCT["min_order"]:
        errors.append("La cantidad mínima es de 1 unidad.")

    if errors:
        return jsonify({"errors": errors}), 400

    prototype = _prototype_by_id(product_id)
    estimate = _estimate_total(quantity)
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    record = {
        "order_id": f"TTN-{uuid4().hex[:8].upper()}",
        "created_at": created_at,
        "customer_name": customer_name,
        "phone": phone,
        "email": email,
        "product_id": prototype["id"],
        "product_name": prototype["name"],
        "quantity": quantity,
        "channel": channel,
        "payment_method": payment_method,
        "notes": notes,
        "estimated_total": estimate["total"],
    }
    store.create(record)

    return (
        jsonify(
            {
                "message": "Pedido anticipado registrado.",
                "order": record,
                "storage": store.backend,
            }
        ),
        201,
    )


@home_bp.route("/contacto", methods=["POST"])
def registrar_contacto():
    data = request.get_json(silent=True) or request.form

    contact_name = (data.get("contact_name") or "").strip()
    contact_channel = (data.get("contact_channel") or "").strip()
    message = (data.get("contact_message") or data.get("message") or "").strip()

    errors = []
    if len(contact_name) < 3:
        errors.append("Escribe tu nombre.")
    if len(contact_channel) < 6:
        errors.append("Agrega un correo o WhatsApp válido.")
    if len(message) < 8:
        errors.append("Escribe un mensaje más claro.")

    if errors:
        return jsonify({"errors": errors}), 400

    record = {
        "message_id": f"MSG-{uuid4().hex[:8].upper()}",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "contact_name": contact_name,
        "contact_channel": contact_channel,
        "message": message,
    }
    store.create_contact(record)

    return (
        jsonify(
            {
                "message": "Consulta registrada.",
                "contact": record,
                "storage": store.backend,
            }
        ),
        201,
    )


@home_bp.route("/api/preordenes", methods=["GET"])
def listar_preordenes():
    limit = request.args.get("limit", 30)
    try:
        limit = max(1, min(int(limit), 100))
    except ValueError:
        limit = 30

    return jsonify({"items": store.list_recent(limit), "storage": store.backend})


@home_bp.route("/api/contactos", methods=["GET"])
def listar_contactos():
    limit = request.args.get("limit", 30)
    try:
        limit = max(1, min(int(limit), 100))
    except ValueError:
        limit = 30

    return jsonify({"items": store.list_recent_contacts(limit), "storage": store.backend})
