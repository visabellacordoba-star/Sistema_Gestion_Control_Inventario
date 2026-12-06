# SISTEMA DE GESTION Y CONTROL DE INVENTARIO

import json
import os
import shutil
import tempfile
from pathlib import Path

# Nombre del archivo donde se guardara el inventario
ARCHIVO = Path(__file__).resolve().parent / "inventario.json"

# Inventario inicial de 15 articulos
inventario_inicial = [
    ["A001", "Teclado", 5, 15],
    ["A002", "Mouse", 18, 20],
    ["A003", "Monitor", 8, 10],
    ["A004", "Audifonos", 12, 10],
    ["A005", "Memoria USB", 25, 30],
    ["A006", "Disco SSD", 4, 12],
    ["A007", "Camara web", 7, 10],
    ["A008", "Parlante", 9, 8],
    ["A009", "Cable HDMI", 3, 15],
    ["A010", "Cargador", 14, 15],
    ["A011", "Portatil", 6, 5],
    ["A012", "Router", 2, 8],
    ["A013", "Mousepad", 20, 15],
    ["A014", "Memoria RAM", 5, 10],
    ["A015", "Adaptador USB", 10, 10]
]

inventario = []


def normalizar_codigo(codigo):
    return codigo.strip().upper()


def validar_inventario(datos):
    if not isinstance(datos, list):
        raise ValueError("El inventario debe ser una lista de articulos.")

    codigos = set()

    for numero, articulo in enumerate(datos, start=1):
        if not isinstance(articulo, list) or len(articulo) != 4:
            raise ValueError(
                f"El articulo {numero} debe contener codigo, nombre, stock y stock minimo."
            )

        codigo, nombre, stock_actual, stock_minimo = articulo

        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError(f"El codigo del articulo {numero} no puede estar vacio.")

        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError(f"El nombre del articulo {numero} no puede estar vacio.")

        codigo_normalizado = normalizar_codigo(codigo)
        if codigo_normalizado in codigos:
            raise ValueError(f"El codigo {codigo_normalizado} esta duplicado.")
        codigos.add(codigo_normalizado)

        if type(stock_actual) is not int or stock_actual < 0:
            raise ValueError(f"El stock del articulo {numero} debe ser un entero no negativo.")

        if type(stock_minimo) is not int or stock_minimo < 0:
            raise ValueError(
                f"El stock minimo del articulo {numero} debe ser un entero no negativo."
            )

    return datos


def crear_respaldo_corrupto():
    respaldo = ARCHIVO.with_name(ARCHIVO.name + ".corrupto")
    numero = 1

    while respaldo.exists():
        respaldo = ARCHIVO.with_name(f"{ARCHIVO.name}.corrupto.{numero}")
        numero += 1

    shutil.copy2(ARCHIVO, respaldo)
    return respaldo


def cargar_inventario():
    if not ARCHIVO.exists():
        datos = [articulo.copy() for articulo in inventario_inicial]
        guardar_datos(datos)
        print("Inventario inicial creado correctamente.")
        return datos

    try:
        with ARCHIVO.open("r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        respaldo = crear_respaldo_corrupto()
        raise ValueError(
            f"El archivo JSON esta dañado. Se conservo una copia en {respaldo.name}; "
            "el archivo original no fue reemplazado."
        ) from error

    datos = validar_inventario(datos)
    print("Inventario cargado correctamente.")
    return datos


def guardar_datos(datos):
    archivo_temporal = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=ARCHIVO.parent,
            delete=False
        ) as archivo:
            archivo_temporal = Path(archivo.name)
            json.dump(datos, archivo, indent=4, ensure_ascii=False)
            archivo.flush()
            os.fsync(archivo.fileno())

        os.replace(archivo_temporal, ARCHIVO)
    except OSError as error:
        raise OSError(f"No se pudo guardar el inventario: {error}") from error
    finally:
        if archivo_temporal is not None and archivo_temporal.exists():
            archivo_temporal.unlink()


# Funcion para guardar el inventario
def guardar_inventario():
    guardar_datos(inventario)
    print("Cambios guardados correctamente.")


# Funcion para mostrar el menu principal
def mostrar_menu():
    print("\n===== SISTEMA DE GESTION DE INVENTARIO =====")
    print("1. Registrar articulo nuevo")
    print("2. Consultar todos los articulos")
    print("3. Buscar articulo por codigo")
    print("4. Actualizar articulo")
    print("5. Eliminar articulo")
    print("6. Registrar entrada de mercancia")
    print("7. Registrar salida de mercancia")
    print("8. Consultar articulos con bajo inventario")
    print("9. Consultar cantidades por reabastecer")
    print("10. Generar reporte de inventario")
    print("0. Salir")


# Funcion para registrar un articulo nuevo
def registrar_articulo():
    print("\n===== REGISTRAR ARTICULO NUEVO =====")

    codigo = normalizar_codigo(input("Ingrese el codigo del articulo: "))

    if not codigo:
        print("El codigo no puede estar vacio.")
        return

    # Verificar si el codigo ya existe
    for articulo in inventario:
        if normalizar_codigo(articulo[0]) == codigo:
            print("El codigo ya se encuentra registrado.")
            return

    nombre = input("Ingrese el nombre del articulo: ").strip()
    if not nombre:
        print("El nombre no puede estar vacio.")
        return

    try:
        stock_actual = int(input("Ingrese el stock actual: "))
        stock_minimo = int(input("Ingrese el stock minimo requerido: "))

        if stock_actual < 0 or stock_minimo < 0:
            print("El stock no puede ser negativo.")
            return

    except ValueError:
        print("Debe ingresar cantidades numericas enteras.")
        return

    # Agregar el nuevo articulo al inventario
    nuevo_articulo = [codigo, nombre, stock_actual, stock_minimo]

    inventario.append(nuevo_articulo)

    guardar_inventario()

    print("Articulo registrado correctamente.")

# Funcion para consultar todos los articulos
def consultar_articulos():
    print("\n===== LISTADO DE ARTICULOS =====")

    if not inventario:
        print("No hay articulos registrados.")
        return

    for articulo in inventario:
        print("------------------------------")
        print("Codigo:", articulo[0])
        print("Nombre:", articulo[1])
        print("Stock actual:", articulo[2])
        print("Stock minimo:", articulo[3])

    print("------------------------------")
    print("Total de articulos registrados:", len(inventario))

# Funcion para buscar un articulo por codigo
def buscar_articulo():
    print("\n===== BUSCAR ARTICULO POR CODIGO =====")

    codigo = normalizar_codigo(
        input("Ingrese el codigo del articulo que desea buscar: ")
    )

    if not codigo:
        print("El codigo no puede estar vacio.")
        return

    encontrado = False

    for articulo in inventario:
        if normalizar_codigo(articulo[0]) == codigo:
            print("\nArticulo encontrado:")
            print("------------------------------")
            print("Codigo:", articulo[0])
            print("Nombre:", articulo[1])
            print("Stock actual:", articulo[2])
            print("Stock minimo:", articulo[3])
            encontrado = True
            break

    if not encontrado:
        print("Articulo no encontrado.")

# Funcion para actualizar un articulo
def actualizar_articulo():
    print("\n===== ACTUALIZAR ARTICULO =====")

    codigo = normalizar_codigo(
        input("Ingrese el codigo del articulo que desea actualizar: ")
    )

    if not codigo:
        print("El codigo no puede estar vacio.")
        return

    encontrado = False

    for articulo in inventario:
        if normalizar_codigo(articulo[0]) == codigo:
            encontrado = True

            print("\nArticulo encontrado:")
            print("Codigo:", articulo[0])
            print("Nombre:", articulo[1])
            print("Stock actual:", articulo[2])
            print("Stock minimo:", articulo[3])

            print("\nIngrese los nuevos datos:")

            nuevo_nombre = input("Nuevo nombre del articulo: ").strip()
            if not nuevo_nombre:
                print("El nombre no puede estar vacio.")
                return

            try:
                nuevo_stock = int(input("Ingrese el nuevo stock actual: "))
                nuevo_minimo = int(input("Ingrese el nuevo stock minimo: "))

                if nuevo_stock < 0 or nuevo_minimo < 0:
                    print("El stock no puede ser negativo.")
                    return

            except ValueError:
                print("Debe ingresar cantidades numericas enteras.")
                return

            articulo[1] = nuevo_nombre
            articulo[2] = nuevo_stock
            articulo[3] = nuevo_minimo

            guardar_inventario()

            print("Articulo actualizado correctamente.")
            break

    if not encontrado:
        print("Articulo no encontrado.")

# Funcion para eliminar un articulo
def eliminar_articulo():
    print("\n===== ELIMINAR ARTICULO =====")

    codigo = normalizar_codigo(
        input("Ingrese el codigo del articulo que desea eliminar: ")
    )

    if not codigo:
        print("El codigo no puede estar vacio.")
        return

    encontrado = False

    for articulo in inventario:
        if normalizar_codigo(articulo[0]) == codigo:
            encontrado = True

            print("\nArticulo encontrado:")
            print("Codigo:", articulo[0])
            print("Nombre:", articulo[1])

            confirmar = input("¿Esta seguro de eliminar este articulo? (S/N): ")

            if confirmar.strip().upper() == "S":
                inventario.remove(articulo)
                guardar_inventario()
                print("Articulo eliminado correctamente.")

            else:
                print("Operacion cancelada.")

            break

    if not encontrado:
        print("Articulo no encontrado.")

# Funcion para registrar entrada de mercancia
def registrar_entrada():
    print("\n===== REGISTRAR ENTRADA DE MERCANCIA =====")

    codigo = normalizar_codigo(input("Ingrese el codigo del articulo: "))

    if not codigo:
        print("El codigo no puede estar vacio.")
        return

    encontrado = False

    for articulo in inventario:
        if normalizar_codigo(articulo[0]) == codigo:
            encontrado = True

            print("Articulo:", articulo[1])
            print("Stock actual:", articulo[2])

            try:
                cantidad = int(input("Ingrese la cantidad de unidades que ingresan: "))

                if cantidad <= 0:
                    print("La cantidad debe ser mayor que cero.")
                    return

            except ValueError:
                print("Debe ingresar una cantidad numerica entera.")
                return
            articulo[2] += cantidad

            guardar_inventario()

            print("Entrada de mercancia registrada correctamente.")
            print("Nuevo stock:", articulo[2])

            break

    if not encontrado:
        print("Articulo no encontrado.")

# Funcion para registrar salida de mercancia
def registrar_salida():
    print("\n===== REGISTRAR SALIDA DE MERCANCIA =====")

    codigo = normalizar_codigo(input("Ingrese el codigo del articulo: "))

    if not codigo:
        print("El codigo no puede estar vacio.")
        return

    encontrado = False

    for articulo in inventario:
        if normalizar_codigo(articulo[0]) == codigo:
            encontrado = True

            print("Articulo:", articulo[1])
            print("Stock actual:", articulo[2])

            try:
                cantidad = int(input("Ingrese la cantidad de unidades que salen: "))
            except ValueError:
                print("Debe ingresar una cantidad numerica entera.")
                return

            if cantidad <= 0:
                print("La cantidad debe ser mayor que cero.")

            elif cantidad > articulo[2]:
                print("Stock insuficiente. No se puede realizar la salida.")

            else:
                articulo[2] -= cantidad

                guardar_inventario()

                print("Salida de mercancia registrada correctamente.")
                print("Nuevo stock:", articulo[2])

            break

    if not encontrado:
        print("Articulo no encontrado.")

# Funcion para consultar articulos con bajo inventario
def consultar_bajo_inventario():
    print("\n===== ARTICULOS CON BAJO INVENTARIO =====")

    encontrados = False

    for articulo in inventario:
        if articulo[2] < articulo[3]:
            encontrados = True

            print("\nCodigo:", articulo[0])
            print("Articulo:", articulo[1])
            print("Stock actual:", articulo[2])
            print("Stock minimo requerido:", articulo[3])

    if not encontrados:
        print("No hay articulos con bajo inventario.")

# Funcion para consultar cantidades por reabastecer
def consultar_reabastecimiento():
    print("\n===== CANTIDADES POR REABASTECER =====")

    total_unidades = 0

    for articulo in inventario:
        stock_actual = articulo[2]
        stock_minimo = articulo[3]

        if stock_actual < stock_minimo:
            cantidad_solicitar = stock_minimo - stock_actual
        else:
            cantidad_solicitar = 0

        print("\nArticulo:", articulo[1])
        print("Codigo:", articulo[0])
        print("Cantidad por solicitar:", cantidad_solicitar)

        total_unidades += cantidad_solicitar

    print("\n------------------------------")
    print("Total de unidades por solicitar:", total_unidades)

# Funcion para generar reporte de inventario
def generar_reporte():
    print("\n===== REPORTE GENERAL DE INVENTARIO =====")

    total_articulos = len(inventario)
    total_unidades = 0
    articulos_bajo_stock = 0
    total_reabastecimiento = 0

    for articulo in inventario:
        stock_actual = articulo[2]
        stock_minimo = articulo[3]

        total_unidades += stock_actual

        if stock_actual < stock_minimo:
            articulos_bajo_stock += 1
            total_reabastecimiento += stock_minimo - stock_actual

    print("\nTotal de articulos registrados:", total_articulos)
    print("Total de unidades disponibles:", total_unidades)
    print("Articulos con bajo inventario:", articulos_bajo_stock)
    print("Total de unidades por reabastecer:", total_reabastecimiento)

    print("\n===== FIN DEL REPORTE =====")

def main():
    global inventario

    try:
        inventario = cargar_inventario()
    except (OSError, ValueError) as error:
        print(f"No se pudo cargar el inventario: {error}")
        return

    print("\nINVENTARIO ACTUAL")
    print("------------------")

    for articulo in inventario:
        print("Codigo:", articulo[0])
        print("Nombre:", articulo[1])
        print("Stock actual:", articulo[2])
        print("Stock minimo:", articulo[3])
        print("------------------")

    while True:
        mostrar_menu()

        opcion = input("Seleccione una opcion: ")

        if opcion == "1":
            registrar_articulo()

        elif opcion == "2":
            consultar_articulos()

        elif opcion == "3":
            buscar_articulo()

        elif opcion == "4":
            actualizar_articulo()

        elif opcion == "5":
            eliminar_articulo()

        elif opcion == "6":
            registrar_entrada()

        elif opcion == "7":
            registrar_salida()

        elif opcion == "8":
            consultar_bajo_inventario()

        elif opcion == "9":
            consultar_reabastecimiento()

        elif opcion == "10":
            generar_reporte()

        elif opcion == "0":
            try:
                guardar_inventario()
            except OSError as error:
                print(f"No se pudo guardar el inventario: {error}")
                continue

            print("Gracias por utilizar el sistema de inventario.")
            break

        else:
            print("Opcion no valida. Intente nuevamente.")


if __name__ == "__main__":
    main()
