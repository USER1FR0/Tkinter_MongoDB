import csv, json, os, subprocess, re
import xml.etree.ElementTree as ET
from xml.dom import minidom
from tkinter import filedialog, messagebox
from utils import db, bd_disponible, ts
from config import BACKUP, MONGODUMP, MONGORESTORE

Grupo = db["Grupo"]
Alumno = db["Alumno"]
PATRON_BACKUP = re.compile(r"^backup_\d{8}_\d{6}$")

def agregar(cve, nom, root):
    if not bd_disponible(root): return
    if not cve or not nom:
        messagebox.showwarning("Aviso", "Ingresa Clave y Nombre."); return
    if Grupo.find_one({"cveGru": cve}):
        messagebox.showwarning("Aviso", f"Ya existe el grupo '{cve}'."); return
    Grupo.insert_one({"cveGru": cve, "nomGru": nom})
    messagebox.showinfo("OK", "Grupo agregado.")

def buscar(cve, nom, root):
    if not bd_disponible(root): return None
    if not cve and not nom:
        datos = list(Grupo.find({}, {"_id": 0}))
        if not datos:
            messagebox.showinfo("Grupos", "No hay grupos registrados."); return None
        lista = "\n".join(f"{d['cveGru']}, {d['nomGru']}" for d in datos)
        messagebox.showinfo("Sin filtro — todos los grupos",
                            f"No se ingresó filtro.\nGrupos registrados:\n\n{lista}")
        return None
    query = {}
    if cve: query["cveGru"] = cve
    if nom: query["nomGru"] = nom
    resultados = list(Grupo.find(query, {"_id": 0}))

    if not resultados:
        messagebox.showwarning("Aviso", "Grupo no encontrado.")
        return None

    if len(resultados) > 1:
        lista = "\n".join(f"{d['cveGru']}, {d['nomGru']}" for d in resultados)
        messagebox.showinfo("Múltiples resultados",
                            f"Se encontraron {len(resultados)} grupos:\n\n{lista}")
        return None

    return resultados[0]

def modificar(cve, nom, root):
    if not bd_disponible(root): return
    if not cve:
        messagebox.showwarning("Aviso", "Ingresa la Clave."); return
    if not Grupo.find_one({"cveGru": cve}):
        messagebox.showwarning("Aviso", "Grupo no existe."); return
    
    cambios = {}
    if nom: cambios["nomGru"] = nom
    
    if not cambios:
        messagebox.showwarning("Aviso", "Ingresa al menos un campo a modificar."); return
    
    Grupo.update_one({"cveGru": cve}, {"$set": cambios})
    messagebox.showinfo("OK", "Grupo modificado.")

def eliminar(cve, root):
    if not bd_disponible(root): return
    if not cve:
        messagebox.showwarning("Aviso", "Ingresa la Clave."); return
    if not Grupo.find_one({"cveGru": cve}):
        messagebox.showwarning("Aviso", "Grupo no existe."); return
    if messagebox.askyesno("Confirmar", f"¿Eliminar grupo '{cve}' y sus alumnos?"):
        Alumno.delete_many({"cveGru": cve})
        Grupo.delete_one({"cveGru": cve})
        messagebox.showinfo("OK", "Grupo y sus alumnos eliminados.")

def eliminar_todos(root):
    if not bd_disponible(root): return
    if messagebox.askyesno("Confirmar", "¿Eliminar TODOS los grupos y sus alumnos?"):
        Alumno.delete_many({})
        Grupo.delete_many({})
        messagebox.showinfo("OK", "Todos los grupos y alumnos eliminados.")

def restaurar_todos():
    if not messagebox.askyesno("Confirmar", "¿Restaurar desde el último backup completo?"): return
    try:
        carpetas = sorted(
            f for f in os.listdir(BACKUP)
            if PATRON_BACKUP.match(f) and os.path.isdir(os.path.join(BACKUP, f))
        )
        if not carpetas:
            messagebox.showwarning("Aviso", "No se encontró ningún backup completo."); return
        origen = os.path.join(BACKUP, carpetas[-1])
        r = subprocess.run(
            [MONGORESTORE, "--db=BD_GrupoAlumno", "--drop",
             os.path.join(origen, "BD_GrupoAlumno")],
            capture_output=True, text=True, timeout=60
        )
        if r.returncode == 0:
            messagebox.showinfo("OK", f"Restaurado desde:\n{origen}")
        else:
            messagebox.showerror("Error", r.stderr)
    except FileNotFoundError:
        messagebox.showerror("Error", f"No se encontró mongorestore en:\n{MONGORESTORE}")
    except subprocess.TimeoutExpired:
        messagebox.showerror("Error", "La restauración tardó demasiado y fue cancelada.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def ejecutar_backup():
    try:
        os.makedirs(BACKUP, exist_ok=True)
        destino = os.path.join(BACKUP, f"backup_{ts()}")
        r = subprocess.run(
            [MONGODUMP, "--db=BD_GrupoAlumno", f"--out={destino}"],
            capture_output=True, text=True, timeout=60
        )
        if r.returncode == 0:
            messagebox.showinfo("OK", f"Backup guardado en:\n{destino}")
        else:
            messagebox.showerror("Error", r.stderr)
    except FileNotFoundError:
        messagebox.showerror("Error", f"No se encontró mongodump en:\n{MONGODUMP}")
    except subprocess.TimeoutExpired:
        messagebox.showerror("Error", "El backup tardó demasiado y fue cancelado.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def exportar_csv(root):
    if not bd_disponible(root): return
    try:
        os.makedirs(BACKUP, exist_ok=True)
        ruta = os.path.join(BACKUP, f"Grupo_{ts()}.csv")
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["cveGru", "nomGru"])
            w.writeheader(); w.writerows(Grupo.find({}, {"_id": 0}))
        messagebox.showinfo("OK", f"CSV exportado:\n{ruta}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def importar_csv(root):
    if not bd_disponible(root): return
    ruta = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
    if not ruta: return
    try:
        with open(ruta, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not {"cveGru", "nomGru"}.issubset(reader.fieldnames or []):
                messagebox.showerror("Error", "Formato inválido. Se requieren: cveGru, nomGru."); return
            for row in reader:
                Grupo.insert_one({"cveGru": row["cveGru"], "nomGru": row["nomGru"]})
        messagebox.showinfo("OK", "CSV importado.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def exportar_json(root):
    if not bd_disponible(root): return
    try:
        os.makedirs(BACKUP, exist_ok=True)
        ruta = os.path.join(BACKUP, f"Grupo_{ts()}.json")
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(list(Grupo.find({}, {"_id": 0})), f, ensure_ascii=False, indent=4)
        messagebox.showinfo("OK", f"JSON exportado:\n{ruta}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def importar_json(root):
    if not bd_disponible(root): return
    ruta = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
    if not ruta: return
    try:
        with open(ruta, encoding="utf-8") as f:
            for d in json.load(f):
                d.pop("_id", None); Grupo.insert_one(d)
        messagebox.showinfo("OK", "JSON importado.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def exportar_xml(root):
    if not bd_disponible(root): return
    try:
        os.makedirs(BACKUP, exist_ok=True)
        ruta = os.path.join(BACKUP, f"Grupo_{ts()}.xml")
        root_xml = ET.Element("Grupos")
        for d in Grupo.find({}, {"_id": 0}):
            g = ET.SubElement(root_xml, "Grupo")
            ET.SubElement(g, "cveGru").text = d["cveGru"]
            ET.SubElement(g, "nomGru").text = d["nomGru"]
        xml_str = minidom.parseString(ET.tostring(root_xml)).toprettyxml(indent="  ")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(xml_str)
        messagebox.showinfo("OK", f"XML exportado:\n{ruta}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def importar_xml(root):
    if not bd_disponible(root): return
    ruta = filedialog.askopenfilename(filetypes=[("XML", "*.xml")])
    if not ruta: return
    try:
        for g in ET.parse(ruta).getroot().findall("Grupo"):
            Grupo.insert_one({"cveGru": g.findtext("cveGru"), "nomGru": g.findtext("nomGru")})
        messagebox.showinfo("OK", "XML importado.")
    except Exception as e:
        messagebox.showerror("Error", str(e))
