import tkinter as tk
import alumno.service as svc
import grupo.service as grupo_svc

def construir(parent):
    win = tk.Frame(parent)

    b = dict(bg="#d9d9d9", relief="raised", bd=2, width=12)
    w = dict(bg="#d9d9d9", relief="raised", bd=2)

    def limpiar():
        clave.delete(0, tk.END)
        nombre.delete(0, tk.END)
        edad.delete(0, tk.END)
        grupo.delete(0, tk.END)

    def buscar():
        r = svc.buscar(clave.get().strip(), nombre.get().strip(),
                    edad.get().strip(), grupo.get().strip(), win)
        if r:
            limpiar()
            clave.insert(0, r["cveAlu"])
            nombre.insert(0, r["nomAlu"])
            edad.insert(0, r["edaAlu"])
            grupo.insert(0, r["cveGru"])

    # Fila 0 - Clave
    tk.Label(win, text="Clave:").grid(row=0, column=0, sticky="e", padx=(8,2), pady=(10,4))
    clave = tk.Entry(win, width=20)
    clave.grid(row=0, column=1, columnspan=2, sticky="w", pady=(10,4))
    tk.Button(win, text="Buscar",  command=buscar,  **b).grid(row=0, column=3, padx=(10,8), pady=(10,4))

    # Fila 1 - Nombre
    tk.Label(win, text="Nombre:").grid(row=1, column=0, sticky="e", padx=(8,2), pady=4)
    nombre = tk.Entry(win, width=20)
    nombre.grid(row=1, column=1, columnspan=2, sticky="w", pady=4)
    tk.Button(win, text="Limpiar", command=limpiar, **b).grid(row=1, column=3, padx=(10,8), pady=4)

    # Fila 2 - Edad
    tk.Label(win, text="Edad:").grid(row=2, column=0, sticky="e", padx=(8,2), pady=4)
    edad = tk.Entry(win, width=20)
    edad.grid(row=2, column=1, columnspan=2, sticky="w", pady=4)

    # Fila 3 - Grupo
    tk.Label(win, text="Grupo:").grid(row=3, column=0, sticky="e", padx=(8,2), pady=4)
    grupo = tk.Entry(win, width=20)
    grupo.grid(row=3, column=1, columnspan=2, sticky="w", pady=4)

    # Fila 4 - Agregar / Modificar / Eliminar
    tk.Button(win, text="Agregar",   command=lambda: [svc.agregar(clave.get().strip(), nombre.get().strip(), edad.get().strip(), grupo.get().strip(), win), limpiar()],   **b).grid(row=4, column=0, padx=8,      pady=4)
    tk.Button(win, text="Modificar", command=lambda: [svc.modificar(clave.get().strip(), nombre.get().strip(), edad.get().strip(), grupo.get().strip(), win), limpiar()], **b).grid(row=4, column=1, padx=2,      pady=4)
    tk.Button(win, text="Eliminar",  command=lambda: [svc.eliminar(clave.get().strip(), win), limpiar()],  **b).grid(row=4, column=3, padx=(10,8), pady=4)

    # Fila 5 - Exportar
    tk.Button(win, text="Exportar csv",  command=lambda: svc.exportar_csv(win),  **b).grid(row=5, column=0, padx=8,      pady=4)
    tk.Button(win, text="Exportar json", command=lambda: svc.exportar_json(win), **b).grid(row=5, column=1, padx=2,      pady=4)
    tk.Button(win, text="Exportar xml",  command=lambda: svc.exportar_xml(win),  **b).grid(row=5, column=3, padx=(10,8), pady=4)

    # Fila 6 - Importar
    tk.Button(win, text="Importar csv",  command=lambda: svc.importar_csv(win),  **b).grid(row=6, column=0, padx=8,      pady=4)
    tk.Button(win, text="Importar json", command=lambda: svc.importar_json(win), **b).grid(row=6, column=1, padx=2,      pady=4)
    tk.Button(win, text="Importar xml",  command=lambda: svc.importar_xml(win),  **b).grid(row=6, column=3, padx=(10,8), pady=4)

    # Filas 7-8 - Botones anchos
    tk.Button(win, text="Eliminar todos los Alumnos",  command=lambda: svc.eliminar_todos(win), **w).grid(row=7, column=0, columnspan=4, padx=8, pady=4,      sticky="ew")
    
    tk.Button(win, text="Backup Base de Datos",            command=lambda: grupo_svc.ejecutar_backup(),    **w).grid(row=8, column=0, columnspan=4, padx=8, pady=4,      sticky="ew")
    tk.Button(win, text="Restaurar Base de Datos", command=lambda: grupo_svc.restaurar_todos(),    **w).grid(row=9, column=0, columnspan=4, padx=8, pady=(4,12), sticky="ew")
    
    return win
