"""Los 4 casos de uso: CU12 artículos, CU03 venta, CU04 cobro y CU07 existencias."""
from nona.models import Articulo, Cliente, Venta, Cobro
from nona.ordenamiento import ordenar_por_insercion

CRITERIOS = {
    "nombre": lambda a: a.nombre.lower(),
    "precio": lambda a: a.precio_venta,
    "stock": lambda a: a.stock,
}


class SistemaNonaMercedes:
    def __init__(self):
        self.articulos = {}  # por código
        self.clientes = {}  # por documento
        self.ventas = []

    # CU12 Gestionar artículos
    def alta_articulo(self, codigo, nombre, categoria, precio, stock, stock_minimo):
        if codigo.strip().upper() in self.articulos:
            raise ValueError(f"Ya existe un artículo con código {codigo.strip().upper()}")
        articulo = Articulo(codigo, nombre, categoria, precio, stock, stock_minimo)
        self.articulos[articulo.codigo] = articulo
        return articulo

    def baja_articulo(self, codigo):
        self.buscar_articulo(codigo).dar_baja()

    def listar_articulos(self, criterio="nombre"):
        activos = [a for a in self.articulos.values() if a.activo]
        return ordenar_por_insercion(activos, CRITERIOS[criterio])

    def buscar_articulo(self, codigo):
        codigo = codigo.strip().upper()
        if codigo not in self.articulos:
            raise ValueError(f"No existe el artículo {codigo}")
        return self.articulos[codigo]

    # CU07 Consultar existencias y alertas
    def consultar_existencias(self, codigo):
        articulo = self.buscar_articulo(codigo)
        return articulo.stock

    def alertas_de_stock(self):
        """Lo que hay que reponer, primero lo más urgente."""
        en_alerta = [a for a in self.articulos.values() if a.activo and a.esta_en_alerta()]
        return ordenar_por_insercion(en_alerta, lambda a: a.stock - a.stock_minimo)

    # CU03 Venta en mostrador
    def iniciar_venta(self):
        venta = Venta(len(self.ventas) + 1)
        self.ventas.append(venta)
        return venta

    def agregar_item(self, venta, codigo, cantidad):
        self.consultar_existencias(codigo)  # include de CU07
        venta.agregar_articulo(self.buscar_articulo(codigo), cantidad)

    def confirmar_venta(self, venta, condicion, documento_cliente=None):
        cliente = self.buscar_cliente(documento_cliente) if documento_cliente else None
        venta.confirmar(condicion, cliente)

    def cancelar_venta(self, venta):
        venta.cancelar()

    # CU04 Registrar cobro
    def registrar_cobro(self, venta, importe, medio_pago="efectivo", efectivo_entregado=0):
        return Cobro(venta, importe, medio_pago, efectivo_entregado)

    def ventas_con_deuda(self):
        return [v for v in self.ventas if v.saldo_pendiente > 0]

    # Clientes
    def registrar_cliente(self, nombre, documento, cuenta_habilitada=False):
        cliente = Cliente(nombre, documento, cuenta_habilitada)
        self.clientes[documento] = cliente
        return cliente

    def buscar_cliente(self, documento):
        if documento not in self.clientes:
            raise ValueError(f"No existe un cliente con documento {documento}")
        return self.clientes[documento]
