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




DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "dbname": "examen_db",
    "user": "postgres",
    "password": "1234",
}




PESO_TAREAS = 25
PESO_P1 = 16
PESO_P2 = 17
PESO_P3 = 17
PESO_EXAMEN = 25

NOTA_MINIMA_APROBACION = 61




def solicitar_texto(mensaje):
    """Solicita una cadena no vacía al usuario."""

    while True:

        valor = input(mensaje).strip()

        if valor:
            return valor

        print("  [Error] El campo no puede estar vacío. Intente de nuevo.")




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




def solicitar_carne():
    """
    Solicita un carné.
    Solo permite números y no permite carnés repetidos.
    """

    while True:

        carne = input("Carné: ").strip()


        # --------------------------------------------------
        # VALIDAR QUE NO ESTE VACIO
        # 

        if not carne:

            print("  [Error] El carné no puede estar vacío. Intente de nuevo.")

            continue


        # --------------------------------------------------
        # VALIDAR QUE SOLO CONTENGA NUMEROS
        # 

        if not carne.isdigit():

            print("  [Error] El carné solo puede contener números. Intente de nuevo.")

            continue


        # --------------------------------------------------
        # VERIFICAR CARNÉ REPETIDO EN POSTGRESQL
        # 

        conn = conectar_bd()


        if conn is None:

            print("  [Error] No fue posible verificar el carné en PostgreSQL.")

            continue


        try:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    SELECT carne
                    FROM estudiantes
                    WHERE carne = %s;
                    """,
                    (carne,)
                )

                resultado = cur.fetchone()


            if resultado is not None:

                print("  [Error] Este carné ya está registrado. Ingrese otro.")

                continue


            return carne


        except Exception as e:

            print(f"  [Error] No se pudo verificar el carné: {e}")


        finally:

            conn.close()




def solicitar_nombre():
    """
    Solicita un nombre.
    Solo permite letras y espacios y no permite nombres repetidos.
    """

    while True:

        nombre = input("Nombre: ").strip()


        # --------------------------------------------------
        # VALIDAR QUE NO ESTE VACIO
        # 

        if not nombre:

            print("  [Error] El nombre no puede estar vacío. Intente de nuevo.")

            continue


        # --------------------------------------------------
        # QUITAR ESPACIOS PARA VALIDAR LETRAS
        # 

        nombre_sin_espacios = nombre.replace(" ", "")


        # --------------------------------------------------
        # VALIDAR QUE SOLO CONTENGA LETRAS
        # 

        if not nombre_sin_espacios.isalpha():

            print("  [Error] El nombre solo puede contener letras. Intente de nuevo.")

            continue


        # --------------------------------------------------
        # VERIFICAR NOMBRE REPETIDO EN POSTGRESQL
        # 

        conn = conectar_bd()


        if conn is None:

            print("  [Error] No fue posible verificar el nombre en PostgreSQL.")

            continue


        try:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    SELECT nombre
                    FROM estudiantes
                    WHERE LOWER(nombre) = LOWER(%s);
                    """,
                    (nombre,)
                )

                resultado = cur.fetchone()


            if resultado is not None:

                print("  [Error] Este nombre ya está registrado. Ingrese otro.")

                continue


            return nombre


        except Exception as e:

            print(f"  [Error] No se pudo verificar el nombre: {e}")


        finally:

            conn.close()




def solicitar_nota(mensaje, nota_maxima):
    """Solicita una nota numérica dentro del rango."""

    while True:

        entrada = input(mensaje).strip()

        try:

            valor = float(entrada)

        except ValueError:

            print(
                "  [Error] Debe ingresar un valor numérico "
                "(no letras). Intente de nuevo."
            )

            continue


        if valor < 0 or valor > nota_maxima:

            print(
                f"  [Error] La nota debe estar entre "
                f"0 y {nota_maxima}. Intente de nuevo."
            )

            continue


        return valor




def redondeo_ingenieril(valor):

    entero = math.floor(valor)

    decimal = valor - entero


    if decimal >= 0.5:

        return entero + 1


    return entero




def calcular_nota_final(tareas, p1, p2, p3, examen):

    suma_exacta = tareas + p1 + p2 + p3 + examen

    return redondeo_ingenieril(suma_exacta)




def determinar_estado(nota_final):

    return (
        "Aprobado"
        if nota_final >= NOTA_MINIMA_APROBACION
        else "Reprobado"
    )




def escribir_txt(registro):

    existe = os.path.isfile(NOTAS_TXT)


    with open(NOTAS_TXT, "a", encoding="utf-8") as f:


        if not existe:

            campos = [
                "Carné",
                "Nombre",
                "Tareas",
                "Parcial1",
                "Parcial2",
                "Parcial3",
                "ExamenFinal",
                "NotaFinal",
                "Estado",
                "Fecha"
            ]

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




def reescribir_txt(registros):
    """Sobrescribe el archivo de texto con la lista de registros actualizada."""

    campos = [
        "Carné",
        "Nombre",
        "Tareas",
        "Parcial1",
        "Parcial2",
        "Parcial3",
        "ExamenFinal",
        "NotaFinal",
        "Estado",
        "Fecha"
    ]

    with open(NOTAS_TXT, "w", encoding="utf-8") as f:

        f.write(SEPARADOR.join(campos) + "\n")

        for r in registros:

            linea = SEPARADOR.join([
                r["carne"],
                r["nombre"],
                f'{r["tareas"]:.2f}',
                f'{r["p1"]:.2f}',
                f'{r["p2"]:.2f}',
                f'{r["p3"]:.2f}',
                f'{r["examen"]:.2f}',
                str(r["nota_final"]),
                r["estado"],
                r["fecha"],
            ])

            f.write(linea + "\n")




def leer_txt():

    registros = []


    if not os.path.isfile(NOTAS_TXT):

        return registros


    with open(NOTAS_TXT, "r", encoding="utf-8") as f:

        lineas = f.readlines()


    for linea in lineas[1:]:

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




def guardar_bd(conn, registro):

    with conn.cursor() as cur:

        cur.execute(
            """
            INSERT INTO estudiantes
                (
                    carne,
                    nombre,
                    tareas,
                    parcial1,
                    parcial2,
                    parcial3,
                    examen_final,
                    nota_final,
                    estado,
                    fecha
                )
            VALUES (
                %s,
                %s,
                %s,
                %s,
                %s,
                %s,
                %s,
                %s,
                %s,
                %s
            )
            """,

            (
                registro["carne"],
                registro["nombre"],
                registro["tareas"],
                registro["p1"],
                registro["p2"],
                registro["p3"],
                registro["examen"],
                registro["nota_final"],
                registro["estado"],
                registro["fecha"]
            ),

        )


    conn.commit()




def leer_bd(conn):

    registros = []


    with conn.cursor() as cur:

        cur.execute("""
            SELECT
                carne,
                nombre,
                tareas,
                parcial1,
                parcial2,
                parcial3,
                examen_final,
                nota_final,
                estado,
                fecha
            FROM estudiantes
            ORDER BY id
        """)


        for fila in cur.fetchall():

            registros.append({

                "carne": fila[0],

                "nombre": fila[1],

                "tareas": float(fila[2]),

                "p1": float(fila[3]),

                "p2": float(fila[4]),

                "p3": float(fila[5]),

                "examen": float(fila[6]),

                "nota_final": fila[7],

                "estado": fila[8],

                "fecha": str(fila[9]),

            })


    return registros




def eliminar_bd(conn, carne):
    """Elimina un estudiante de la base de datos PostgreSQL por carné."""

    with conn.cursor() as cur:

        cur.execute(
            """
            DELETE FROM estudiantes
            WHERE carne = %s;
            """,
            (carne,)
        )

        filas_afectadas = cur.rowcount

    conn.commit()

    return filas_afectadas




def eliminar_estudiante():
    """Elimina un estudiante tanto del archivo .txt como de PostgreSQL."""

    print("\n--- Eliminación de Estudiante ---")

    carne = input("Ingrese el carné del estudiante a eliminar: ").strip()

    if not carne:

        print("  [Error] Debe ingresar un número de carné.")

        return


    # --------------------------------------------------
    # ELIMINAR DEL ARCHIVO TXT
    # 

    registros = leer_txt()

    encontrado_txt = False

    registros_actualizados = []


    for r in registros:

        if r["carne"] == carne:

            encontrado_txt = True

        else:

            registros_actualizados.append(r)


    if encontrado_txt:

        reescribir_txt(registros_actualizados)

        print(f"Registro eliminado exitosamente de '{NOTAS_TXT}'.")

    else:

        print(f"[Aviso] El carné no fue encontrado en '{NOTAS_TXT}'.")


    # --------------------------------------------------
    # ELIMINAR DE POSTGRESQL
    # 

    conn = conectar_bd()


    if conn is None:

        print("[Error] No se pudo conectar a PostgreSQL para eliminar el registro.")

        return


    try:

        filas = eliminar_bd(conn, carne)


        if filas > 0:

            print("Registro eliminado exitosamente de la base de datos PostgreSQL.")

        else:

            print("[Aviso] El carné no fue encontrado en PostgreSQL.")


    except Exception as e:

        print(f"[Error al eliminar de la base de datos]: {e}")


    finally:

        conn.close()




def ingreso_datos_estudiante():

    print("\n--- Ingreso de Datos del Estudiante ---")


    # ======================================================
    # CARNÉ CON VALIDACIONES
    # 

    carne = solicitar_carne()


    # ======================================================
    # NOMBRE CON VALIDACIONES
    # 

    nombre = solicitar_nombre()


    

    tareas = solicitar_nota(
        f"Nota de Tareas (0-{PESO_TAREAS}): ",
        PESO_TAREAS
    )


    p1 = solicitar_nota(
        f"Nota de Parcial 1 (0-{PESO_P1}): ",
        PESO_P1
    )


    p2 = solicitar_nota(
        f"Nota de Parcial 2 (0-{PESO_P2}): ",
        PESO_P2
    )


    p3 = solicitar_nota(
        f"Nota de Parcial 3 (0-{PESO_P3}): ",
        PESO_P3
    )


    examen = solicitar_nota(
        f"Nota de Examen Final (0-{PESO_EXAMEN}): ",
        PESO_EXAMEN
    )


    # ======================================================
    # CALCULAR NOTA FINAL
    # 

    nota_final = calcular_nota_final(
        tareas,
        p1,
        p2,
        p3,
        examen
    )


    # ======================================================
    # DETERMINAR ESTADO
    # 

    estado = determinar_estado(nota_final)


    # ======================================================
    # CREAR REGISTRO
    # 

    registro = {

        "carne": carne,

        "nombre": nombre,

        "tareas": tareas,

        "p1": p1,

        "p2": p2,

        "p3": p3,

        "examen": examen,

        "nota_final": nota_final,

        "estado": estado,

        "fecha": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),

    }


    print(
        f"\nNota final: "
        f"{nota_final} puntos -> {estado}"
    )


    # ======================================================
    # GUARDAR EN TXT
    # 

    escribir_txt(registro)

    print(
        f"Registro guardado en "
        f"'{NOTAS_TXT}'."
    )


    # ======================================================
    # GUARDAR EN POSTGRESQL
    # 

    conn = conectar_bd()


    if conn is None:

        print("\n[Error de conexión a la base de datos]")

        print(
            "No fue posible conectar a PostgreSQL. "
            "El registro ya quedó"
        )

        print(
            f"guardado de forma segura en "
            f"'{NOTAS_TXT}'. Finalizando el programa."
        )

        sys.exit(1)


    try:

        guardar_bd(conn, registro)

        print(
            "Registro guardado también en "
            "la base de datos PostgreSQL."
        )


    except Exception as e:

        print(
            f"\n[Error al escribir en "
            f"la base de datos]: {e}"
        )

        print(
            f"El registro ya quedó guardado "
            f"de forma segura en '{NOTAS_TXT}'."
        )

        print(
            "Finalizando el programa "
            "de manera segura."
        )

        conn.close()

        sys.exit(1)


    finally:

        conn.close()




def obtener_registros():

    conn = conectar_bd()


    if conn is not None:

        try:

            registros = leer_bd(conn)

        finally:

            conn.close()


        return registros


    return leer_txt()




def mostrar_historial():

    print(
        "\n--- Historial de Estudiantes Registrados ---"
    )


    registros = obtener_registros()


    if not registros:

        print(
            "Aún no hay estudiantes registrados."
        )

        return


    encabezado = (
        f'{"Carné":<12}'
        f'{"Nombre":<22}'
        f'{"Tareas":>8}'
        f'{"P1":>6}'
        f'{"P2":>6}'
        f'{"P3":>6}'
        f'{"Examen":>8}'
        f'{"Final":>8}'
        f'{"Estado":>12}'
    )


    print(encabezado)

    print("-" * len(encabezado))


    for r in registros:

        print(
            f'{r["carne"]:<12}'
            f'{r["nombre"]:<22}'
            f'{r["tareas"]:>8.2f}'
            f'{r["p1"]:>6.2f}'
            f'{r["p2"]:>6.2f}'
            f'{r["p3"]:>6.2f}'
            f'{r["examen"]:>8.2f}'
            f'{r["nota_final"]:>8}'
            f'{r["estado"]:>12}'
        )




def dashboard_graficas():

    print(
        "\n--- Módulo de Analítica Visual ---"
    )


    if not MATPLOTLIB_DISPONIBLE:

        print(
            "[Error] matplotlib no está instalado. "
            "Ejecute: pip install matplotlib"
        )

        return


    registros = obtener_registros()


    if not registros:

        print(
            "Aún no hay estudiantes registrados "
            "para graficar."
        )

        return


    grafica_rendimiento_individual(registros)

    grafica_indice_aprobacion(registros)

    grafica_desempeno_por_rubro(registros)


    plt.show()




def grafica_rendimiento_individual(registros):

    etiquetas = [

        r["nombre"]
        if r["nombre"]
        else r["carne"]

        for r in registros

    ]


    notas = [

        r["nota_final"]

        for r in registros

    ]


    plt.figure(
        "Rendimiento Individual"
    )


    plt.bar(
        etiquetas,
        notas,
        color="steelblue"
    )


    plt.axhline(
        NOTA_MINIMA_APROBACION,
        color="red",
        linestyle="--",
        label=f"Nota mínima ({NOTA_MINIMA_APROBACION})"
    )


    plt.xlabel(
        "Estudiante"
    )


    plt.ylabel(
        "Nota Final"
    )


    plt.title(
        "Análisis de Rendimiento Individual"
    )


    plt.xticks(
        rotation=45,
        ha="right"
    )


    plt.legend()


    plt.tight_layout()




def grafica_indice_aprobacion(registros):

    aprobados = sum(

        1
        for r in registros
        if r["estado"] == "Aprobado"

    )


    reprobados = (
        len(registros) - aprobados
    )


    plt.figure(
        "Índice de Aprobación"
    )


    plt.pie(
        [aprobados, reprobados],
        labels=[
            "Aprobado",
            "Reprobado"
        ],
        autopct="%1.1f%%",
        colors=[
            "mediumseagreen",
            "indianred"
        ],
        startangle=90
    )


    plt.title(
        "Índice de Aprobación del Curso"
    )


    plt.axis(
        "equal"
    )




def grafica_desempeno_por_rubro(registros):

    n = len(registros)


    promedios = {

        "Tareas":
            sum(
                r["tareas"]
                for r in registros
            ) / n,

        "Parcial 1":
            sum(
                r["p1"]
                for r in registros
            ) / n,

        "Parcial 2":
            sum(
                r["p2"]
                for r in registros
            ) / n,

        "Parcial 3":
            sum(
                r["p3"]
                for r in registros
            ) / n,

        "Examen Final":
            sum(
                r["examen"]
                for r in registros
            ) / n,

    }


    plt.figure(
        "Desempeño por Rubro"
    )


    plt.bar(
        promedios.keys(),
        promedios.values(),
        color="darkorange"
    )


    plt.xlabel(
        "Rubro de Evaluación"
    )


    plt.ylabel(
        "Promedio del Grupo"
    )


    plt.title(
        "Análisis de Desempeño por Rubro"
    )


    plt.tight_layout()




MENU = """
=====================================================
   SISTEMA DE ANALÍTICA ACADÉMICA
=====================================================
1. Ingreso de Datos del Estudiante
2. Historial de Datos
3. Módulo de Analítica Visual (Dashboard de Graficas)
4. Eliminar Estudiante
5. Salir del programa
-----------------------------------------------------
"""




def main():

    while True:

        print(MENU)


        opcion = input(
            "Seleccione una opción (1-5): "
        ).strip()


        if opcion == "1":

            ingreso_datos_estudiante()


        elif opcion == "2":

            mostrar_historial()


        elif opcion == "3":

            dashboard_graficas()


        elif opcion == "4":

            eliminar_estudiante()


        elif opcion == "5":

            print(
                "Saliendo del programa. ¡Hasta luego!"
            )

            sys.exit(0)


        else:

            print(
                "Opción no válida. "
                "Debe seleccionar un número entre 1 y 5."
            )




if __name__ == "__main__":

    try:

        main()


    except KeyboardInterrupt:

        print(
            "\nPrograma interrumpido por el usuario. "
            "Saliendo de forma segura."
        )

        sys.exit(0)