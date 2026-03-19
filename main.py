import tkinter as tk
import grupo.view as grupo_vista
import alumno.view as alumno_vista

def mostrar(frame):
    for f in (frame_grupo, frame_alumno):
        f.grid_remove()
    frame.grid(row=1, column=0, sticky="nsew")

root = tk.Tk()
root.title("Base de Datos Grupo_Alumno")
root.resizable(False, False)

# Navbar
nav = tk.Frame(root, bg="#c0c0c0")
nav.grid(row=0, column=0, sticky="ew")
b = dict(bg="#d9d9d9", relief="raised", bd=2, width=16)
tk.Button(nav, text="Grupos",  command=lambda: mostrar(frame_grupo),  **b).grid(row=0, column=0, padx=8, pady=6)
tk.Button(nav, text="Alumnos", command=lambda: mostrar(frame_alumno), **b).grid(row=0, column=1, padx=8, pady=6)

# Frames contenidos
frame_grupo  = grupo_vista.construir(root)
frame_alumno = alumno_vista.construir(root)

mostrar(frame_grupo)
root.mainloop()