import pymongo as mc
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from tkinter import messagebox
from datetime import datetime
from config import MONGO_URI, MONGO_DB

def crear_conexion():
    cliente = mc.MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
    cliente.admin.command("ping")
    return cliente

def ts():
    return datetime.now().strftime("%Y%m%d_%H%M%S")

# Conexión global compartida
try:
    conexion     = crear_conexion()
    db           = conexion[MONGO_DB]
except (ConnectionFailure, ServerSelectionTimeoutError, Exception):
    import tkinter as tk, sys
    r = tk.Tk(); r.withdraw()
    resp = messagebox.askretrycancel(
        "Error de conexión",
        "No se pudo conectar a MongoDB.\n\n¿Reintentar o cerrar?"
    )
    r.destroy()
    if resp:
        try:
            conexion = crear_conexion()
            db       = conexion[MONGO_DB]
        except Exception:
            sys.exit(1)
    else:
        sys.exit(0)

def bd_disponible(root):
    try:
        conexion.admin.command("ping")
        return True
    except Exception:
        resp = messagebox.askretrycancel(
            "Sin conexión",
            "Se perdió la conexión con MongoDB.\n\n¿Reintentar o cerrar?"
        )
        if resp:
            return bd_disponible(root)
        root.destroy()
        return False
