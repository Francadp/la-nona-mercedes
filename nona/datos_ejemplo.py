"""Datos inventados para probar el sistema."""


def cargar_datos_ejemplo(sistema):
    # código, nombre, categoría, precio, stock, stock mínimo
    sistema.alta_articulo("FAC01", "Medialuna", "Facturas", 450, 40, 24)
    sistema.alta_articulo("FAC02", "Vigilante", "Facturas", 500, 10, 12)
    sistema.alta_articulo("PAN01", "Pan de molde", "Panadería", 3200, 6, 4)
    sistema.alta_articulo("KIO01", "Alfajor triple", "Kiosco", 1200, 30, 10)
    sistema.alta_articulo("KIO02", "Gaseosa 500 ml", "Kiosco", 1600, 3, 6)
    sistema.registrar_cliente("Marta Ríos", "30111222")
    sistema.registrar_cliente("Almacén La Esquina", "20304445556", cuenta_habilitada=True)
    return sistema
