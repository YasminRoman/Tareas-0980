#!/usr/bin/env python3
import os
import sys
import math
from datetime import datetime

try:
    import psycopg2
    PSYCOPG2_DISPONIBLE = True
except ImportError:
    PSYCOPG2_DISPONIBLE = False

try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_DISPONIBLE = True
except ImportError:
    MATPLOTLIB_DISPONIBLE = False

NOTAS_TXT = "notas.txt"
SEPARADOR = "|"

# Configuración adaptada a tu base de datos nueva
DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "dbname": "examen_db",        
    "user": "postgres",
    "password": "1234", 
}

# Ponderaciones de cada rubro (en puntos)
PESO_TAREAS = 25
PESO_P1 = 16
PESO_P2 = 17
PESO_P3 = 17
PESO_EXAMEN = 25
NOTA_MINIMA_APROBACION = 61

def solicitar_texto(mensaje):
    """Solicita una cadena no vacía al usuario, reintentando si es inválida."""
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("  [Error] El campo no puede estar vacío. Intente de nuevo.")


def solicitar_nota(mensaje, nota_maxima):
    """Solicita una nota numérica dentro del rango [0, nota_maxima]."""
    while True:
        entrada = input(mensaje).strip()
        try:
            valor = float(entrada)
        except ValueError:
            print("  [Error] Debe ingresar un valor numérico (no letras). Intente de nuevo.")
            continue
        if valor < 0 or valor > nota_maxima:
            print(f"  [Error] La nota debe estar entre 0 y {nota_maxima}. Intente de nuevo.")
            continue
        return valor


def redondeo_ingenieril(valor):
    """Aplica la regla de redondeo de ingeniería: >= 0.5 sube, si no trunca."""
    entero = math.floor(valor)
    decimal = valor - entero
    if decimal >= 0.5:
        return entero + 1
    return entero


def calcular_nota_final(tareas, p1, p2, p3, examen):
    """Suma las cinco ponderaciones y aplica el redondeo de ingeniería."""
    suma_exacta = tareas + p1 + p2 + p3 + examen
    return redondeo_ingenieril(suma_exacta)


def determinar_estado(nota_final):
    """Devuelve 'Aprobado' o 'Reprobado' según la nota mínima del curso."""
    return "Aprobado" if nota_final >= NOTA_MINIMA_APROBACION else "Reprobado"


def escribir_txt(registro):
    """Agrega un registro al final de notas.txt, creando el archivo y el
    encabezado si aún no existe."""
    existe = os.path.isfile(NOTAS_TXT)
    with open(NOTAS_TXT, "a", encoding="utf-8") as f:
        if not existe:
            campos = ["Carné", "Nombre", "Tareas", "Parcial1", "Parcial2",
                      "Parcial3", "ExamenFinal", "NotaFinal", "Estado", "Fecha"]
            f.write(SEPARADOR.join(campos) + "\n")
        linea = SEPARADOR.join([
            registro["carne"],
            registro["nombre"],
            f'{registro["tareas"]:.2f}',
            f'{registro["p1"]:.2f}',
            f'{registro["p2"]:.2f}',
            f'{registro["p3"]:.2f}',
            f'{registro["examen"]:.2f}',
            str(registro["nota_final"]),
            registro["estado"],
            registro["fecha"],
        ])
        f.write(linea + "\n")


def leer_txt():
    """Lee todos los registros almacenados en notas.txt."""
    registros = []
    if not os.path.isfile(NOTAS_TXT):
        return registros
    with open(NOTAS_TXT, "r", encoding="utf-8") as f:
        lineas = f.readlines()
    for linea in lineas[1:]:  # se omite el encabezado
        linea = linea.strip()
        if not linea:
            continue
        partes = linea.split(SEPARADOR)
        if len(partes) != 10:
            continue
        registros.append({
            "carne": partes[0],
            "nombre": partes[1],
            "tareas": float(partes[2]),
            "p1": float(partes[3]),
            "p2": float(partes[4]),
            "p3": float(partes[5]),
            "examen": float(partes[6]),
            "nota_final": int(partes[7]),
            "estado": partes[8],
            "fecha": partes[9],
        })
    return registros


def conectar_bd():
    """Intenta conectar a PostgreSQL. Devuelve la conexión o None si falla."""
    if not PSYCOPG2_DISPONIBLE:
        print("\n[Aviso] El módulo psycopg2 no está instalado.")
        return None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        crear_tabla(conn)
        return conn
    except Exception as e:
        print(f"\n[Detalle del error de conexión]: {e}")
        return None


def crear_tabla(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS estudiantes (
                id SERIAL PRIMARY KEY,
                carne VARCHAR(20) NOT NULL,
                nombre VARCHAR(100) NOT NULL,
                tareas NUMERIC(5,2),
                parcial1 NUMERIC(5,2),
                parcial2 NUMERIC(5,2),
                parcial3 NUMERIC(5,2),
                examen_final NUMERIC(5,2),
                nota_final INTEGER,
                estado VARCHAR(12),
                fecha TIMESTAMP
            );
        """)
    conn.commit()


def guardar_bd(conn, registro):
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO estudiantes
                (carne, nombre, tareas, parcial1, parcial2, parcial3,
                 examen_final, nota_final, estado, fecha)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (registro["carne"], registro["nombre"], registro["tareas"],
             registro["p1"], registro["p2"], registro["p3"],
             registro["examen"], registro["nota_final"], registro["estado"],
             registro["fecha"]),
        )
    conn.commit()


def leer_bd(conn):
    registros = []
    with conn.cursor() as cur:
        cur.execute("""
            SELECT carne, nombre, tareas, parcial1, parcial2, parcial3,
                   examen_final, nota_final, estado, fecha
            FROM estudiantes ORDER BY id
        """)
        for fila in cur.fetchall():
            registros.append({
                "carne": fila[0], "nombre": fila[1], "tareas": float(fila[2]),
                "p1": float(fila[3]), "p2": float(fila[4]), "p3": float(fila[5]),
                "examen": float(fila[6]), "nota_final": fila[7],
                "estado": fila[8], "fecha": str(fila[9]),
            })
    return registros


def ingreso_datos_estudiante():
    print("\n--- Ingreso de Datos del Estudiante ---")
    carne = solicitar_texto("Carné: ")
    nombre = solicitar_texto("Nombre: ")
    tareas = solicitar_nota(f"Nota de Tareas (0-{PESO_TAREAS}): ", PESO_TAREAS)
    p1 = solicitar_nota(f"Nota de Parcial 1 (0-{PESO_P1}): ", PESO_P1)
    p2 = solicitar_nota(f"Nota de Parcial 2 (0-{PESO_P2}): ", PESO_P2)
    p3 = solicitar_nota(f"Nota de Parcial 3 (0-{PESO_P3}): ", PESO_P3)
    examen = solicitar_nota(f"Nota de Examen Final (0-{PESO_EXAMEN}): ", PESO_EXAMEN)

    nota_final = calcular_nota_final(tareas, p1, p2, p3, examen)
    estado = determinar_estado(nota_final)

    registro = {
        "carne": carne, "nombre": nombre, "tareas": tareas, "p1": p1,
        "p2": p2, "p3": p3, "examen": examen, "nota_final": nota_final,
        "estado": estado, "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    print(f"\nNota final: {nota_final} puntos -> {estado}")

    # 1. El archivo de texto se escribe siempre primero: garantiza persistencia.
    escribir_txt(registro)
    print(f"Registro guardado en '{NOTAS_TXT}'.")

    # 2. Se intenta guardar también en PostgreSQL.
    conn = conectar_bd()
    if conn is None:
        print("\n[Error de conexión a la base de datos]")
        print("No fue posible conectar a PostgreSQL. El registro ya quedó")
        print(f"guardado de forma segura en '{NOTAS_TXT}'. Finalizando el programa.")
        sys.exit(1)

    try:
        guardar_bd(conn, registro)
        print("Registro guardado también en la base de datos PostgreSQL.")
    except Exception as e:
        print(f"\n[Error al escribir en la base de datos]: {e}")
        print(f"El registro ya quedó guardado de forma segura en '{NOTAS_TXT}'.")
        print("Finalizando el programa de manera segura.")
        conn.close()
        sys.exit(1)
    finally:
        conn.close()


def obtener_registros():
    """Obtiene los registros desde PostgreSQL si está disponible; si no,
    recurre al archivo de texto."""
    conn = conectar_bd()
    if conn is not None:
        try:
            registros = leer_bd(conn)
        finally:
            conn.close()
        return registros
    return leer_txt()


def mostrar_historial():
    print("\n--- Historial de Estudiantes Registrados ---")
    registros = obtener_registros()
    if not registros:
        print("Aún no hay estudiantes registrados.")
        return

    encabezado = (f'{"Carné":<12}{"Nombre":<22}{"Tareas":>8}{"P1":>6}{"P2":>6}'
                  f'{"P3":>6}{"Examen":>8}{"Final":>8}{"Estado":>12}')
    print(encabezado)
    print("-" * len(encabezado))
    for r in registros:
        print(f'{r["carne"]:<12}{r["nombre"]:<22}{r["tareas"]:>8.2f}{r["p1"]:>6.2f}'
              f'{r["p2"]:>6.2f}{r["p3"]:>6.2f}{r["examen"]:>8.2f}'
              f'{r["nota_final"]:>8}{r["estado"]:>12}')


def dashboard_graficas():
    print("\n--- Módulo de Analítica Visual ---")
    if not MATPLOTLIB_DISPONIBLE:
        print("[Error] matplotlib no está instalado. Ejecute: pip install matplotlib")
        return

    registros = obtener_registros()
    if not registros:
        print("Aún no hay estudiantes registrados para graficar.")
        return

    grafica_rendimiento_individual(registros)
    grafica_indice_aprobacion(registros)
    grafica_desempeno_por_rubro(registros)
    plt.show()


def grafica_rendimiento_individual(registros):
    etiquetas = [r["nombre"] if r["nombre"] else r["carne"] for r in registros]
    notas = [r["nota_final"] for r in registros]

    plt.figure("Rendimiento Individual")
    plt.bar(etiquetas, notas, color="steelblue")
    plt.axhline(NOTA_MINIMA_APROBACION, color="red", linestyle="--",
                label=f"Nota mínima ({NOTA_MINIMA_APROBACION})")
    plt.xlabel("Estudiante")
    plt.ylabel("Nota Final")
    plt.title("Análisis de Rendimiento Individual")
    plt.xticks(rotation=45, ha="right")
    plt.legend()
    plt.tight_layout()


def grafica_indice_aprobacion(registros):
    aprobados = sum(1 for r in registros if r["estado"] == "Aprobado")
    reprobados = len(registros) - aprobados

    plt.figure("Índice de Aprobación")
    plt.pie([aprobados, reprobados], labels=["Aprobado", "Reprobado"],
            autopct="%1.1f%%", colors=["mediumseagreen", "indianred"],
            startangle=90)
    plt.title("Índice de Aprobación del Curso")
    plt.axis("equal")


def grafica_desempeno_por_rubro(registros):
    n = len(registros)
    promedios = {
        "Tareas": sum(r["tareas"] for r in registros) / n,
        "Parcial 1": sum(r["p1"] for r in registros) / n,
        "Parcial 2": sum(r["p2"] for r in registros) / n,
        "Parcial 3": sum(r["p3"] for r in registros) / n,
        "Examen Final": sum(r["examen"] for r in registros) / n,
    }

    plt.figure("Desempeño por Rubro")
    plt.bar(promedios.keys(), promedios.values(), color="darkorange")
    plt.xlabel("Rubro de Evaluación")
    plt.ylabel("Promedio del Grupo")
    plt.title("Análisis de Desempeño por Rubro")
    plt.tight_layout()



MENU = """
=====================================================
   SISTEMA DE ANALÍTICA ACADÉMICA
=====================================================
1. Ingreso de Datos del Estudiante
2. Historial de Datos
3. Módulo de Analítica Visual (Dashboard de Gráficas)
4. Salir del programa
-----------------------------------------------------
"""


def main():
    while True:
        print(MENU)
        opcion = input("Seleccione una opción (1-4): ").strip()

        if opcion == "1":
            ingreso_datos_estudiante()
        elif opcion == "2":
            mostrar_historial()
        elif opcion == "3":
            dashboard_graficas()
        elif opcion == "4":
            print("Saliendo del programa. ¡Hasta luego!")
            sys.exit(0)
        else:
            print("Opción no válida. Debe seleccionar un número entre 1 y 4.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nPrograma interrumpido por el usuario. Saliendo de forma segura.")
        sys.exit(0)