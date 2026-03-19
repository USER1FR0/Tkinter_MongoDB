import csv, json, os
import xml.etree.ElementTree as ET
from xml.dom import minidom
from tkinter import filedialog, messagebox
from utils import db, bd_disponible, ts
from config import BACKUP

Alumno = db["Alumno"]
Grupo  = db["Grupo"]

def agregar(cve, nom, eda, cveGru, root):
    if not bd_disponible(root): return
    if not cve or not nom or not eda or not cveGru:
        messagebox.showwarning("Aviso", "Todos los campos son requeridos."); return
    if not Grupo.find_one({"cveGru": cveGru}):
        messagebox.showwarning("Aviso", f"El grupo '{cveGru}' no existe."); return
    if Alumno.find_one({"cveAlu": int(cve)}):
        messagebox.showwarning("Aviso", f"Ya existe el alumno con clave '{cve}'."); return
    # validar que cve y eda sean numéricos
    try:
        cve = int(cve)
        eda = int(eda)
    except ValueError:
        messagebox.showwarning("Aviso", "Clave y Edad deben ser números enteros.")
        return
    Alumno.insert_one({"cveAlu": int(cve), "nomAlu": nom, "edaAlu": int(eda), "cveGru": cveGru})
    messagebox.showinfo("OK", "Alumno agregado.")

def buscar(cve, nom, eda, cveGru, root):
    if not bd_disponible(root): return None
    if not cve and not nom and not eda and not cveGru:
        datos = list(Alumno.find({}, {"_id": 0}))
        if not datos:
            messagebox.showinfo("Alumnos", "No hay alumnos registrados."); return None
        lista = "\n".join(f"{d['cveAlu']}   | {d['nomAlu']}  | {d['edaAlu']} | {d['cveGru']}" for d in datos)
        messagebox.showinfo("Sin filtro — todos los alumnos",
                            f"No se ingresó filtro.\nAlumnos registrados:\n\nClave  | Nombre  | Edad  | Grupo   \n\n{lista}")
        return None
    query = {}
    if cve:
        try: query["cveAlu"] = int(cve)
        except ValueError:
            messagebox.showwarning("Aviso", "La Clave debe ser un número."); return None
    if nom:    query["nomAlu"] = nom
    if eda:
        try: query["edaAlu"] = int(eda)
        except ValueError:
            messagebox.showwarning("Aviso", "La Edad debe ser un número."); return None
    if cveGru: query["cveGru"] = cveGru
    resultados = list(Alumno.find(query, {"_id": 0}))

    if not resultados:
        messagebox.showwarning("Aviso", "Alumno no encontrado.")
        return None

    if len(resultados) > 1:
        lista = "\n".join(f"{d['cveAlu']}   | {d['nomAlu']}  | {d['edaAlu']} | {d['cveGru']}" for d in resultados)
        messagebox.showinfo("Múltiples resultados",
                            f"Se encontraron {len(resultados)} alumnos: \n\nClave  | Nombre  | Edad  | Grupo    \n\Tn{lista}")
        return None

    return resultados[0]

def modificar(cve, nom, eda, cveGru, root):
    if not bd_disponible(root): return
    if not cve:
        messagebox.showwarning("Aviso", "Ingresa la Clave."); return
    try:
        cve = int(cve)
    except ValueError:
        messagebox.showwarning("Aviso", "La Clave debe ser un número."); return
    if not Alumno.find_one({"cveAlu": cve}):
        messagebox.showwarning("Aviso", "Alumno no existe."); return

    cambios = {}
    if nom: cambios["nomAlu"] = nom
    if eda:
        try: cambios["edaAlu"] = int(eda)
        except ValueError:
            messagebox.showwarning("Aviso", "La Edad debe ser un número."); return
    if cveGru:
        if not Grupo.find_one({"cveGru": cveGru}):
            messagebox.showwarning("Aviso", f"El grupo '{cveGru}' no existe."); return
        cambios["cveGru"] = cveGru

    if not cambios:
        messagebox.showwarning("Aviso", "Ingresa al menos un campo a modificar."); return

    Alumno.update_one({"cveAlu": cve}, {"$set": cambios})
    messagebox.showinfo("OK", "Alumno modificado.")

def eliminar(cve, root):
    if not bd_disponible(root): return
    if not cve:
        messagebox.showwarning("Aviso", "Ingresa la Clave."); return
    if not Alumno.find_one({"cveAlu": int(cve)}):
        messagebox.showwarning("Aviso", "Alumno no existe."); return
    if messagebox.askyesno("Confirmar", f"¿Eliminar alumno '{cve}'?"):
        Alumno.delete_one({"cveAlu": int(cve)})
        messagebox.showinfo("OK", "Alumno eliminado.")

def eliminar_todos(root):
    if not bd_disponible(root): return
    if messagebox.askyesno("Confirmar", "¿Eliminar TODOS los alumnos?"):
        Alumno.delete_many({})
        messagebox.showinfo("OK", "Todos los alumnos eliminados.")

def exportar_csv(root):
    if not bd_disponible(root): return
    try:
        os.makedirs(BACKUP, exist_ok=True)
        ruta = os.path.join(BACKUP, f"Alumno_{ts()}.csv")
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["cveAlu", "nomAlu", "edaAlu", "cveGru"])
            w.writeheader(); w.writerows(Alumno.find({}, {"_id": 0}))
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
            if not {"cveAlu", "nomAlu", "edaAlu", "cveGru"}.issubset(reader.fieldnames or []):
                messagebox.showerror("Error", "Formato inválido. Se requieren: cveAlu, nomAlu, edaAlu, cveGru."); return
            for row in reader:
                Alumno.insert_one({"cveAlu": int(row["cveAlu"]), "nomAlu": row["nomAlu"],
                                   "edaAlu": int(row["edaAlu"]), "cveGru": row["cveGru"]})
        messagebox.showinfo("OK", "CSV importado.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def exportar_json(root):
    if not bd_disponible(root): return
    try:
        os.makedirs(BACKUP, exist_ok=True)
        ruta = os.path.join(BACKUP, f"Alumno_{ts()}.json")
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(list(Alumno.find({}, {"_id": 0})), f, ensure_ascii=False, indent=4)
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
                d.pop("_id", None); Alumno.insert_one(d)
        messagebox.showinfo("OK", "JSON importado.")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def exportar_xml(root):
    if not bd_disponible(root): return
    try:
        os.makedirs(BACKUP, exist_ok=True)
        ruta = os.path.join(BACKUP, f"Alumno_{ts()}.xml")
        root_xml = ET.Element("Alumnos")
        for d in Alumno.find({}, {"_id": 0}):
            a = ET.SubElement(root_xml, "Alumno")
            ET.SubElement(a, "cveAlu").text = str(d["cveAlu"])
            ET.SubElement(a, "nomAlu").text = d["nomAlu"]
            ET.SubElement(a, "edaAlu").text = str(d["edaAlu"])
            ET.SubElement(a, "cveGru").text = d["cveGru"]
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
        for a in ET.parse(ruta).getroot().findall("Alumno"):
            Alumno.insert_one({
                "cveAlu": int(a.findtext("cveAlu")),
                "nomAlu": a.findtext("nomAlu"),
                "edaAlu": int(a.findtext("edaAlu")),
                "cveGru": a.findtext("cveGru")
            })
        messagebox.showinfo("OK", "XML importado.")
    except Exception as e:
        messagebox.showerror("Error", str(e))
