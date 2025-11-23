"""
Script para poblar datos iniciales de SIGRES
Ejecutar con: python manage.py shell < poblar_datos_iniciales.py
"""

from autenticacion.models import Rol
from salas.models import Edificio, TipoSala, Equipamiento, Sala

print("Poblando datos iniciales de SIGRES...")

# Crear roles
print("\n1. Creando roles...")
roles_data = [
    {
        'nombre': 'ESTUDIANTE',
        'descripcion': 'Rol de estudiante con permisos b\u00e1sicos para reservar salas de estudio. Puede crear, modificar y cancelar sus propias reservas individuales.'
    },
    {
        'nombre': 'PROFESOR',
        'descripcion': 'Rol de profesor con permisos extendidos. Puede reservar laboratorios y crear reservas m\u00faltiples para sus clases. Incluye todos los permisos de estudiante.'
    },
    {
        'nombre': 'ADMINISTRADOR',
        'descripcion': 'Rol de administrador con acceso completo al sistema. Puede gestionar usuarios, salas, ver reportes, configurar el sistema y acceder a todas las funcionalidades.'
    }
]

for rol_data in roles_data:
    rol, created = Rol.objects.get_or_create(
        nombre=rol_data['nombre'],
        defaults={'descripcion': rol_data['descripcion']}
    )
    if created:
        print(f"   - Creado: {rol}")
    else:
        print(f"   - Ya existe: {rol}")

# Crear edificios
print("\n2. Creando edificios...")
edificios_data = [
    {'nombre': 'Edificio Central', 'codigo': 'A', 'direccion': 'Calle 1 #1-1', 'descripcion': 'Edificio principal del campus'},
    {'nombre': 'Edificio de Ingenier\u00edas', 'codigo': 'B', 'direccion': 'Calle 2 #2-2', 'descripcion': 'Edificio de facultades de ingenier\u00eda'},
    {'nombre': 'Edificio de Laboratorios', 'codigo': 'C1', 'direccion': 'Calle 3 #3-3', 'descripcion': 'Edificio especializado en laboratorios'},
]

for edif_data in edificios_data:
    edif, created = Edificio.objects.get_or_create(
        codigo=edif_data['codigo'],
        defaults=edif_data
    )
    if created:
        print(f"   - Creado: {edif}")
    else:
        print(f"   - Ya existe: {edif}")

# Crear tipos de sala
print("\n3. Creando tipos de sala...")
tipos_data = [
    {'nombre': 'ESTUDIO', 'requiere_autorizacion_especial': False, 'descripcion': 'Sala para estudio individual o grupal'},
    {'nombre': 'LABORATORIO', 'requiere_autorizacion_especial': True, 'descripcion': 'Laboratorio especializado con equipamiento t\u00e9cnico'},
    {'nombre': 'AUDITORIO', 'requiere_autorizacion_especial': False, 'descripcion': 'Auditorio para eventos y conferencias'},
    {'nombre': 'COMPUTO', 'requiere_autorizacion_especial': False, 'descripcion': 'Sala con computadores disponibles'},
]

for tipo_data in tipos_data:
    tipo, created = TipoSala.objects.get_or_create(
        nombre=tipo_data['nombre'],
        defaults=tipo_data
    )
    if created:
        print(f"   - Creado: {tipo}")
    else:
        print(f"   - Ya existe: {tipo}")

# Crear equipamiento
print("\n4. Creando cat\u00e1logo de equipamiento...")
equipamiento_data = [
    {'nombre': 'Proyector', 'descripcion': 'Proyector HD con conectividad HDMI'},
    {'nombre': 'Tablero Digital', 'descripcion': 'Tablero interactivo digital'},
    {'nombre': 'Sistema de Audio', 'descripcion': 'Equipo de sonido profesional'},
    {'nombre': 'Computadores', 'descripcion': 'Computadores de escritorio disponibles'},
    {'nombre': 'Wi-Fi', 'descripcion': 'Conexi\u00f3n inal\u00e1mbrica a internet'},
    {'nombre': 'Aire Acondicionado', 'descripcion': 'Sistema de climatizaci\u00f3n'},
]

equipamientos = {}
for eq_data in equipamiento_data:
    eq, created = Equipamiento.objects.get_or_create(
        nombre=eq_data['nombre'],
        defaults=eq_data
    )
    equipamientos[eq.nombre] = eq
    if created:
        print(f"   - Creado: {eq}")
    else:
        print(f"   - Ya existe: {eq}")

# Crear salas de muestra
print("\n5. Creando salas de muestra...")
salas_data = [
    {
        'codigo': 'A-101',
        'nombre': '101',
        'edificio_codigo': 'A',
        'piso': '1',
        'tipo_nombre': 'ESTUDIO',
        'capacidad': 20,
        'descripcion': 'Sala de estudio peque\u00f1a',
        'equipamiento_nombres': ['Wi-Fi', 'Aire Acondicionado']
    },
    {
        'codigo': 'A-102',
        'nombre': '102',
        'edificio_codigo': 'A',
        'piso': '1',
        'tipo_nombre': 'ESTUDIO',
        'capacidad': 30,
        'descripcion': 'Sala de estudio mediana',
        'equipamiento_nombres': ['Proyector', 'Wi-Fi', 'Aire Acondicionado']
    },
    {
        'codigo': 'B-201',
        'nombre': '201',
        'edificio_codigo': 'B',
        'piso': '2',
        'tipo_nombre': 'COMPUTO',
        'capacidad': 40,
        'descripcion': 'Sala de c\u00f3mputo con 40 estaciones',
        'equipamiento_nombres': ['Computadores', 'Proyector', 'Wi-Fi', 'Aire Acondicionado']
    },
    {
        'codigo': 'C1-LAB01',
        'nombre': 'Lab-01',
        'edificio_codigo': 'C1',
        'piso': '1',
        'tipo_nombre': 'LABORATORIO',
        'capacidad': 25,
        'descripcion': 'Laboratorio de f\u00edsica',
        'equipamiento_nombres': ['Computadores', 'Tablero Digital', 'Wi-Fi']
    },
    {
        'codigo': 'A-AUD',
        'nombre': 'Auditorio Principal',
        'edificio_codigo': 'A',
        'piso': '3',
        'tipo_nombre': 'AUDITORIO',
        'capacidad': 200,
        'descripcion': 'Auditorio principal con capacidad para 200 personas',
        'equipamiento_nombres': ['Proyector', 'Sistema de Audio', 'Wi-Fi', 'Aire Acondicionado']
   }
]

for sala_data in salas_data:
    edificio = Edificio.objects.get(codigo=sala_data['edificio_codigo'])
    tipo = TipoSala.objects.get(nombre=sala_data['tipo_nombre'])
    
    sala, created = Sala.objects.get_or_create(
        codigo=sala_data['codigo'],
        defaults={
            'nombre': sala_data['nombre'],
            'edificio': edificio,
            'piso': sala_data['piso'],
            'tipo': tipo,
            'capacidad': sala_data['capacidad'],
            'descripcion': sala_data['descripcion'],
        }
    )
    
    # Agregar equipamiento
    if created:
        for eq_nombre in sala_data['equipamiento_nombres']:
            if eq_nombre in equipamientos:
                sala.equipamiento.add(equipamientos[eq_nombre])
        print(f"   - Creada: {sala} (Capacidad: {sala.capacidad})")
    else:
        print(f"   - Ya existe: {sala}")

print("\n\u00a1Datos iniciales poblados correctamente!")
print("\nResumen:")
print(f"  - Roles: {Rol.objects.count()}")
print(f"  - Edificios: {Edificio.objects.count()}")
print(f"  - Tipos de sala: {TipoSala.objects.count()}")
print(f"  - Equipamiento: {Equipamiento.objects.count()}")
print(f"  - Salas: {Sala.objects.count()}")
