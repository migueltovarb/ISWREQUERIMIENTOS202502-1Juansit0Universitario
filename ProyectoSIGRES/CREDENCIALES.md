# CREDENCIALES DE ACCESO - SIGRES
## Universidad Cooperativa de Colombia

---

## 🔐 ADMINISTRADORES (Acceso Total)

### Usuario 1: Superadministrador
```
Usuario:     admin
Contraseña:  admin123
Nombre:      Carlos Administrador
Email:       admin@ucc.edu.co
Código:      ADM001
Teléfono:    3001234567
```
**Permisos:** Superusuario, acceso completo a Django Admin

### Usuario 2: Coordinador
```
Usuario:     coord.sistemas
Contraseña:  coord123
Nombre:      María Coordinadora
Email:       maria.coord@ucc.edu.co
Código:      ADM002
Teléfono:    3001234568
```
**Permisos:** Staff, gestión de salas y usuarios

---

## 👨‍🏫 PROFESORES (Acceso Extendido)

### Profesor 1
```
Usuario:     juan.profesor
Contraseña:  prof123
Nombre:      Juan García
Email:       juan.garcia@ucc.edu.co
Código:      PROF001
Teléfono:    3101234567
```

### Profesor 2
```
Usuario:     lucia.profe
Contraseña:  prof123
Nombre:      Lucía Martínez
Email:       lucia.martinez@ucc.edu.co
Código:      PROF002
Teléfono:    3101234568
```

### Profesor 3
```
Usuario:     pedro.docente
Contraseña:  prof123
Nombre:      Pedro Rodríguez
Email:       pedro.rodriguez@ucc.edu.co
Código:      PROF003
Teléfono:    3101234569
```

**Permisos:** 
- Reservar laboratorios
- Crear reservas múltiples
- Acceso prioritario a salas

---

## 🎓 ESTUDIANTES (Acceso Básico)

### Estudiante 1
```
Usuario:     ana.estudiante
Contraseña:  est123
Nombre:      Ana López
Email:       ana.lopez@ucc.edu.co
Código:      EST001
Teléfono:    3201234567
```

### Estudiante 2
```
Usuario:     carlos.est
Contraseña:  est123
Nombre:      Carlos Pérez
Email:       carlos.perez@ucc.edu.co
Código:      EST002
Teléfono:    3201234568
```

### Estudiante 3
```
Usuario:     laura.gomez
Contraseña:  est123
Nombre:      Laura Gómez
Email:       laura.gomez@ucc.edu.co
Código:      EST003
Teléfono:    3201234569
```

### Estudiante 4
```
Usuario:     miguel.torres
Contraseña:  est123
Nombre:      Miguel Torres
Email:       miguel.torres@ucc.edu.co
Código:      EST004
Teléfono:    3201234570
```

### Estudiante 5
```
Usuario:     sofia.ruiz
Contraseña:  est123
Nombre:      Sofía Ruiz
Email:       sofia.ruiz@ucc.edu.co
Código:      EST005
Teléfono:    3201234571
```

**Permisos:**
- Reservar salas de estudio
- Ver disponibilidad
- Gestionar reservas propias

---

## 🌐 ACCESO AL SISTEMA

**URL del Panel Admin:**
```
http://127.0.0.1:8000/admin
```

**Iniciar servidor:**
```bash
cd /Users/juansit0/Desktop/WIKKKK
source venv/bin/activate
python manage.py runserver
```

---

## 📊 RESUMEN

| Rol | Cantidad | Contraseña por Defecto |
|-----|----------|------------------------|
| Administradores | 2 | admin123 / coord123 |
| Profesores | 3 | prof123 |
| Estudiantes | 5 | est123 |
| **TOTAL** | **10** | - |

---

## 💾 UBICACIÓN EN BASE DE DATOS

**Archivo de base de datos:**
```
/Users/juansit0/Desktop/WIKKKK/db.sqlite3
```

**Tablas:**
- `auth_user` - Datos de usuario de Django
- `autenticacion_perfilusuario` - Perfiles con rol y datos institucionales
- `autenticacion_rol` - Definición de roles

**Consultar en Django Shell:**
```python
python manage.py shell

# Ver todos los usuarios
from django.contrib.auth.models import User
for u in User.objects.all():
    print(f"{u.username} - {u.get_full_name()}")

# Ver usuarios por rol
from autenticacion.models import PerfilUsuario
for p in PerfilUsuario.objects.all():
    print(f"{p.user.username} - {p.rol} - {p.correo_institucional}")
```

---

## 🔒 NOTAS DE SEGURIDAD

⚠️ **IMPORTANTE:** Estas contraseñas son solo para desarrollo/testing.

En producción deberías:
1. Cambiar todas las contraseñas
2. Usar contraseñas fuertes y únicas
3. Implementar autenticación institucional (LDAP/SSO)
4. Activar HTTPS
5. Configurar política de contraseñas en Django

---

**Archivo generado:** 2025-11-23  
**Sistema:** SIGRES v1.0 - Sprint 1
