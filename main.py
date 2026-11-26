"""Menú de La Nona Mercedes: una opción por caso de uso. Se corre con: uv run main.py"""
from nona.sistema import SistemaNonaMercedes
from nona.datos_ejemplo import cargar_datos_ejemplo
from nona.models import MEDIOS_DE_PAGO


def pedir_opcion(mensaje, opciones):
    """Pregunta hasta que la respuesta sea una de las opciones."""
    while True:
        validas = "/".join(opciones)
        respuesta = input(f"{mensaje} ({validas}): ").strip().lower()
        if respuesta in opciones:
            return respuesta
        print("  Opción inválida.")


def pedir_entero(mensaje):
    """Pregunta hasta que se escriba un número entero."""
    while True:
        try:
            return int(input(mensaje))
        except ValueError:
            print("  Escribí un número entero.")


# CU12 Gestionar artículos
def menu_articulos(sistema):
    print("\n--- CU12 Gestionar artículos ---")
    print("1. Listar ordenados   2. Dar de alta   3. Dar de baja")
    opcion = input("Opción: ")
    if opcion == "1":
        criterio = pedir_opcion("Ordenar por", ("nombre", "precio", "stock"))
        for articulo in sistema.listar_articulos(criterio):
            print(" ", articulo)
    elif opcion == "2":
        articulo = sistema.alta_articulo(input("Código: "), input("Nombre: "), input("Categoría: "),
                                         pedir_entero("Precio: $"), pedir_entero("Stock: "),
                                         pedir_entero("Stock mínimo: "))
        print("  ✔ Creado:", articulo)
    elif opcion == "3":
        sistema.baja_articulo(input("Código: "))
        print("  ✔ Dado de baja.")


# CU03 Venta en mostrador
def menu_venta(sistema):
    venta = sistema.iniciar_venta()
    print(f"\n--- CU03 Venta en mostrador N° {venta.numero} ---")
    while True:
        codigo = input("Código del artículo (Enter para terminar): ").strip()
        if not codigo:
            break
        try:
            sistema.agregar_item(venta, codigo, pedir_entero("Cantidad: "))
        except ValueError as error:
            print("  ✘", error)
        print(f"  Total: ${venta.calcular_total()}")
    if not venta.detalles or input("¿Confirmar la venta? (s/n): ").lower() != "s":
        sistema.cancelar_venta(venta)
        print("  Venta cancelada.")
        return
    condicion = pedir_opcion("¿Contado o fiado?", ("contado", "fiado"))
    documento = input("Documento del cliente (Enter si no hace falta): ").strip() or None
    try:
        sistema.confirmar_venta(venta, condicion, documento)
    except ValueError as error:
        sistema.cancelar_venta(venta)
        print("  ✘", error, "→ la venta se canceló.")
        return
    for detalle in venta.detalles:
        print(" ", detalle)
    print(f"  ✔ Venta confirmada. Total ${venta.calcular_total()}")
    if condicion == "contado":
        try:
            cobrar(sistema, venta)  # se cobra en el momento
        except ValueError as error:
            print("  ✘", error, "→ podés cobrarla desde la opción 3.")
    else:
        print(f"  Queda en la cuenta de {venta.cliente.nombre}: debe ${venta.cliente.consultar_saldo()}")


# CU04 Registrar cobro
def cobrar(sistema, venta):
    medio = pedir_opcion("Medio de pago", MEDIOS_DE_PAGO)
    if venta.condicion == "contado":
        importe = venta.saldo_pendiente  # al contado se cobra todo
    else:
        importe = pedir_entero(f"Importe (debe ${venta.saldo_pendiente}): $")
    efectivo = pedir_entero("Efectivo entregado: $") if medio == "efectivo" else 0
    cobro = sistema.registrar_cobro(venta, importe, medio, efectivo)
    print("  ✔", cobro)
    if venta.saldo_pendiente > 0:
        print(f"  Queda debiendo ${venta.saldo_pendiente}")


def menu_cobros(sistema):
    print("\n--- CU04 Registrar cobro ---")
    deudas = sistema.ventas_con_deuda()
    if not deudas:
        print("  No hay ventas con deuda.")
        return
    for venta in deudas:
        print(" ", venta)
    numero = pedir_entero("N° de venta: ")
    venta = next((v for v in deudas if v.numero == numero), None)
    if venta is None:
        print("  ✘ Esa venta no tiene deuda.")
        return
    cobrar(sistema, venta)


# CU07 Existencias y alertas
def menu_existencias(sistema):
    print("\n--- CU07 Existencias y alertas ---")
    alertas = sistema.alertas_de_stock()
    if not alertas:
        print("  No hay artículos para reponer.")
    for articulo in alertas:  # del más urgente al menos urgente
        print(f"  ⚠ {articulo.nombre}: hay {articulo.stock}, mínimo {articulo.stock_minimo}")


# Menú principal
def main():
    sistema = cargar_datos_ejemplo(SistemaNonaMercedes())
    opciones = {"1": menu_articulos, "2": menu_venta, "3": menu_cobros, "4": menu_existencias}
    while True:
        print("\n===== LA NONA MERCEDES =====")
        print("1. Gestionar artículos (CU12)")
        print("2. Venta en mostrador (CU03)")
        print("3. Registrar cobro (CU04)")
        print("4. Existencias y alertas (CU07)")
        print("0. Salir")
        opcion = input("Opción: ").strip()
        if opcion == "0":
            break
        if opcion in opciones:
            try:
                opciones[opcion](sistema)
            except ValueError as error:  # muestro el error y sigo
                print("  ✘", error)


if __name__ == "__main__":
    main()
