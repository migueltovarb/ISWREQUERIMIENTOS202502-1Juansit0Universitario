import csv
import os
import time

ARCHIVO = "contactos.csv"

# Crear archivo si no existe
if not os.path.exists(ARCHIVO):
    with open(ARCHIVO, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["nombre", "telefono", "correo", "cargo"])

def cargar_contactos():
    """Carga los contactos desde el archivo CSV."""
    contactos = []
    with open(ARCHIVO, "r", newline="") as f:
        reader = csv.DictReader(f)
        for fila in reader:
            contactos.append(fila)
    return contactos
"""si lee esto profe me saluda a la familia"""

def guardar_contactos(contactos):
    """Guarda los contactos en el archivo CSV."""
    with open(ARCHIVO, "w", newline="") as f:
        fieldnames = ["nombre", "telefono", "correo", "cargo"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(contactos)

def registrar_contacto():
    """Permite registrar un nuevo contacto en el directorio."""
    print("\n--- Registrar nuevo contacto ---")
    nombre = input("Nombre: ").strip()
    telefono = input("Número de teléfono: ").strip()
    correo = input("Correo electrónico: ").strip().lower()
    cargo = input("Cargo en la empresa: ").strip()

    contactos = cargar_contactos()

    # Validar correo y teléfono únicos
    for c in contactos:
        if c["correo"] == correo:
            print("Error: Ya existe un contacto con ese correo electrónico.")
            return
        if c["telefono"] == telefono:
            print("Error: Ya existe un contacto con ese número de teléfono.")
            return

    nuevo = {"nombre": nombre, "telefono": telefono, "correo": correo, "cargo": cargo}
    contactos.append(nuevo)
    guardar_contactos(contactos)
    print("Contacto registrado correctamente.")

def buscar_contacto():
    """Permite buscar un contacto por nombre o correo."""
    print("\n--- Buscar contacto ---")
    criterio = input("Ingrese nombre o correo a buscar: ").strip().lower()
    contactos = cargar_contactos()

    encontrados = [c for c in contactos if criterio in c["nombre"].lower() or criterio in c["correo"].lower()]

    if encontrados:
        print("\nContactos encontrados:")
        for c in encontrados:
            print(f"Nombre: {c['nombre']} | Teléfono: {c['telefono']} | Correo: {c['correo']} | Cargo: {c['cargo']}")
    else:
        print("No existe ningún contacto con ese criterio.")

def listar_contactos():
    """Lista todos los contactos registrados."""
    print("\n--- Lista de contactos ---")
    contactos = cargar_contactos()
    if contactos:
        for c in contactos:
            print(f"Nombre: {c['nombre']} | Teléfono: {c['telefono']} | Correo: {c['correo']} | Cargo: {c['cargo']}")
    else:
        print("No hay contactos registrados.")

def eliminar_contacto():
    """Elimina un contacto existente por correo."""
    print("\n--- Eliminar contacto ---")
    correo = input("Ingrese el correo electrónico del contacto a eliminar: ").strip().lower()
    contactos = cargar_contactos()

    if not any(c["correo"] == correo for c in contactos):
        print("No existe un contacto con ese correo.")
        return

    nuevos = [c for c in contactos if c["correo"] != correo]
    guardar_contactos(nuevos)
    print("Contacto eliminado correctamente.")

def menu():
    """Menú principal del sistema."""
    while True:
        print("\n=== SISTEMA DE DIRECTORIO CONNECTME ===")
        print("1. Registrar nuevo contacto")
        print("2. Buscar contacto")
        print("3. Listar contactos")
        print("4. Eliminar contacto")
        print("5. Salir")
        opcion = input("Seleccione una opción: ").strip()

        inicio = time.time()

        if opcion == "1":
            registrar_contacto()
        elif opcion == "2":
            buscar_contacto()
        elif opcion == "3":
            listar_contactos()
        elif opcion == "4":
            eliminar_contacto()
        elif opcion == "5":
            print("Saliendo del sistema. Información guardada en contactos.csv.")
            break
        else:
            print("Opción inválida. Intente nuevamente.")

        fin = time.time()
        duracion = fin - inicio
        if duracion > 1:
            print("Advertencia: el sistema tardó más de 1 segundo en responder.")

        input("\nPresione ENTER para continuar...")

if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\nEjecución interrumpida. Los datos fueron guardados correctamente.")
#jcld#