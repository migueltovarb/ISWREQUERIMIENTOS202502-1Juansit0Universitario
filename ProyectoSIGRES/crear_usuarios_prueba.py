"""
Script para crear usuarios de prueba en SIGRES
Ejecutar con: python manage.py shell < crear_usuarios_prueba.py
"""

from django.contrib.auth.models import User
from autenticacion.models import Rol, PerfilUsuario

print("Creando usuarios de prueba para SIGRES...\n")

# Obtener o crear roles
rol_estudiante, _ = Rol.objects.get_or_create(
    nombre='ESTUDIANTE',
    defaults={'descripcion': 'Rol de estudiante con permisos básicos'}
)
rol_profesor, _ = Rol.objects.get_or_create(
    nombre='PROFESOR',
    defaults={'descripcion': 'Rol de profesor con permisos extendidos'}
)
rol_admin, _ = Rol.objects.get_or_create(
    nombre='ADMINISTRADOR',
    defaults={'descripcion': 'Rol de administrador con acceso completo'}
)

# Lista de usuarios a crear
usuarios_data = [
    # ADMINISTRADORES
    {
        'username': 'admin',
        'first_name': 'Carlos',
        'last_name': 'Administrador',
        'email': 'admin@ucc.edu.co',
        'password': 'admin123',
        'rol': rol_admin,
        'codigo': 'ADM001',
        'telefono': '3001234567',
        'is_staff': True,
        'is_superuser': True
    },
    {
        'username': 'coord.sistemas',
        'first_name': 'María',
        'last_name': 'Coordinadora',
        'email': 'maria.coord@ucc.edu.co',
        'password': 'coord123',
        'rol': rol_admin,
        'codigo': 'ADM002',
        'telefono': '3001234568',
        'is_staff': True,
        'is_superuser': False
    },
    
    # PROFESORES
    {
        'username': 'juan.profesor',
        'first_name': 'Juan',
        'last_name': 'García',
        'email': 'juan.garcia@ucc.edu.co',
        'password': 'prof123',
        'rol': rol_profesor,
        'codigo': 'PROF001',
        'telefono': '3101234567',
        'is_staff': False,
        'is_superuser': False
    },
    {
        'username': 'juan.profe',
        'first_name': 'Juan',
        'last_name': 'García',
        'email': 'juan.profe@ucc.edu.co',
        'password': 'prof1234',
        'rol': rol_profesor,
        'codigo': 'PROF004',
        'telefono': '3101234572',
        'is_staff': False,
        'is_superuser': False
    },
    {
        'username': 'lucia.profe',
        'first_name': 'Lucía',
        'last_name': 'Martínez',
        'email': 'lucia.martinez@ucc.edu.co',
        'password': 'prof123',
        'rol': rol_profesor,
        'codigo': 'PROF002',
        'telefono': '3101234568',
        'is_staff': False,
        'is_superuser': False
    },
    {
        'username': 'pedro.docente',
        'first_name': 'Pedro',
        'last_name': 'Rodríguez',
        'email': 'pedro.rodriguez@ucc.edu.co',
        'password': 'prof123',
        'rol': rol_profesor,
        'codigo': 'PROF003',
        'telefono': '3101234569',
        'is_staff': False,
        'is_superuser': False
    },
    
    # ESTUDIANTES
    {
        'username': 'ana.estudiante',
        'first_name': 'Ana',
        'last_name': 'López',
        'email': 'ana.lopez@ucc.edu.co',
        'password': 'est123',
        'rol': rol_estudiante,
        'codigo': 'EST001',
        'telefono': '3201234567',
        'is_staff': False,
        'is_superuser': False
    },
    {
        'username': 'carlos.est',
        'first_name': 'Carlos',
        'last_name': 'Pérez',
        'email': 'carlos.perez@ucc.edu.co',
        'password': 'est123',
        'rol': rol_estudiante,
        'codigo': 'EST002',
        'telefono': '3201234568',
        'is_staff': False,
        'is_superuser': False
    },
    {
        'username': 'laura.gomez',
        'first_name': 'Laura',
        'last_name': 'Gómez',
        'email': 'laura.gomez@ucc.edu.co',
        'password': 'est123',
        'rol': rol_estudiante,
        'codigo': 'EST003',
        'telefono': '3201234569',
        'is_staff': False,
        'is_superuser': False
    },
    {
        'username': 'miguel.torres',
        'first_name': 'Miguel',
        'last_name': 'Torres',
        'email': 'miguel.torres@ucc.edu.co',
        'password': 'est123',
        'rol': rol_estudiante,
        'codigo': 'EST004',
        'telefono': '3201234570',
        'is_staff': False,
        'is_superuser': False
    },
    {
        'username': 'sofia.ruiz',
        'first_name': 'Sofía',
        'last_name': 'Ruiz',
        'email': 'sofia.ruiz@ucc.edu.co',
        'password': 'est123',
        'rol': rol_estudiante,
        'codigo': 'EST005',
        'telefono': '3201234571',
        'is_staff': False,
        'is_superuser': False
    },
]

print("=" * 80)
print("CREANDO USUARIOS")
print("=" * 80)

for user_data in usuarios_data:
    # Extraer datos del perfil
    rol = user_data.pop('rol')
    codigo = user_data.pop('codigo')
    telefono = user_data.pop('telefono')
    password = user_data.pop('password')
    
    # Crear o actualizar usuario
    user, user_created = User.objects.get_or_create(
        username=user_data['username'],
        defaults=user_data
    )
    
    if user_created:
        user.set_password(password)
        user.save()
        status = "✓ CREADO"
        color = "\033[92m"  # Verde
    else:
        # Actualizar contraseña si ya existe
        user.set_password(password)
        user.save()
        status = "○ ACTUALIZADO"
        color = "\033[93m"  # Amarillo
    
    # Crear o actualizar perfil
    perfil, perfil_created = PerfilUsuario.objects.get_or_create(
        user=user,
        defaults={
            'rol': rol,
            'correo_institucional': user.email,
            'codigo_institucional': codigo,
            'telefono': telefono,
            'activo': True,
            'bloqueado': False
        }
    )
    
    if not perfil_created:
        # Actualizar perfil si ya existía
        perfil.rol = rol
        perfil.correo_institucional = user.email
        perfil.codigo_institucional = codigo
        perfil.telefono = telefono
        perfil.save()
    
    reset = "\033[0m"
    print(f"{color}{status}{reset} | {user.username:20} | {rol.get_nombre_display():15} | {user.get_full_name()}")

print("\n" + "=" * 80)
print("RESUMEN DE USUARIOS CREADOS")
print("=" * 80)

# Estadísticas
total_users = User.objects.count()
total_estudiantes = PerfilUsuario.objects.filter(rol__nombre='ESTUDIANTE').count()
total_profesores = PerfilUsuario.objects.filter(rol__nombre='PROFESOR').count()
total_admins = PerfilUsuario.objects.filter(rol__nombre='ADMINISTRADOR').count()

print(f"\nTotal de usuarios: {total_users}")
print(f"  - Administradores: {total_admins}")
print(f"  - Profesores: {total_profesores}")
print(f"  - Estudiantes: {total_estudiantes}")

print("\n" + "=" * 80)
print("CREDENCIALES DE ACCESO")
print("=" * 80)

print("\n🔐 ADMINISTRADORES:")
print("   Usuario: admin              | Contraseña: admin123")
print("   Usuario: coord.sistemas      | Contraseña: coord123")

print("\n👨‍🏫 PROFESORES:")
print("   Usuario: juan.profesor       | Contraseña: prof123")
print("   Usuario: juan.profe          | Contraseña: prof1234")
print("   Usuario: lucia.profe         | Contraseña: prof123")
print("   Usuario: pedro.docente       | Contraseña: prof123")

print("\n🎓 ESTUDIANTES:")
print("   Usuario: ana.estudiante      | Contraseña: est123")
print("   Usuario: carlos.est          | Contraseña: est123")
print("   Usuario: laura.gomez         | Contraseña: est123")
print("   Usuario: miguel.torres       | Contraseña: est123")
print("   Usuario: sofia.ruiz          | Contraseña: est123")

print("\n" + "=" * 80)
print("¡Usuarios creados exitosamente!")
print("Ahora puedes acceder a http://127.0.0.1:8000/admin con cualquiera de las credenciales")
print("=" * 80 + "\n")
