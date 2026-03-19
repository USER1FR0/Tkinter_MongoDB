## Interfaz para gestionar base de datos MongoDB

### Estructura de la BD
**Base de datos:** `BD_GrupoAlumno`

**Colección Grupo:**
```json
{
  "cveGru": String,
  "nomGru": String
}
```

**Colección Alumno:**
```json
{
  "cveAlu": Number,
  "nomAlu": String,
  "edaAlu": Number,
  "cveGru": String
}
```

### Tecnologías
- Python
- Tkinter
- PyMongo

### Requisitos
- Python 3.x
- MongoDB corriendo en `localhost:27017`
- MongoDB Database Tools instalado (mongodump/mongorestore)
- Instalar dependencia: `pip install pymongo`

### Ejecución
```bash
python main.py
```

### Funcionalidades
- CRUD completo para Grupos y Alumnos
- Integridad referencial: no permite alumnos en grupos inexistentes
- Eliminación en cascada: al eliminar un grupo se eliminan sus alumnos
- Exportar e importar en CSV, JSON y XML
- Backup y restauración con mongodump/mongorestore
