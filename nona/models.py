"""Clases del diagrama de clases de La Nona Mercedes."""

MEDIOS_DE_PAGO = ("efectivo", "transferencia", "tarjeta", "qr")


class Articulo:
    def __init__(self, codigo: str, nombre: str, categoria: str, precio_venta: float,
                 stock: int = 0, stock_minimo: int = 0):
        if not codigo or not nombre:
            raise ValueError("El código y el nombre son obligatorios")
        if stock < 0 or stock_minimo < 0:
            raise ValueError("El stock no puede ser negativo")
        self.codigo = codigo.strip().upper()  # así "fac01 " y "FAC01" son el mismo
        self.nombre = nombre
        self.categoria = categoria
        self.precio_venta = precio_venta  # pasa por el setter y se valida
        self.stock_minimo = stock_minimo
        # privado, solo cambia con actualizar_stock()
        self.__stock = stock
        self.activo = True  # en vez de borrarlo, se da de baja

    # precio con getter y setter
    @property
    def precio_venta(self):
        return self.__precio_venta

    @precio_venta.setter
    def precio_venta(self, valor):
        if not isinstance(valor, (int, float)):
            raise TypeError("El precio debe ser un número")
        if valor <= 0:
            raise ValueError("El precio debe ser mayor a cero")
        self.__precio_venta = valor

    # stock: se puede leer pero no asignar
    @property
    def stock(self):
        return self.__stock

    def actualizar_stock(self, cantidad: int):
        """Suma o resta stock. Nunca queda negativo."""
        if self.__stock + cantidad < 0:
            raise ValueError(f"Stock insuficiente de {self.nombre}: hay {self.__stock}")
        self.__stock += cantidad

    def esta_en_alerta(self) -> bool:
        """True si hay que reponer."""
        return self.__stock <= self.stock_minimo

    def dar_baja(self):
        self.activo = False

    def __str__(self):
        alerta = " ⚠ reponer" if self.esta_en_alerta() else ""
        return f"{self.codigo} - {self.nombre} - ${self.precio_venta} - stock: {self.stock}{alerta}"


class Cliente:
    def __init__(self, nombre: str, documento: str, cuenta_habilitada: bool = False):
        if not nombre or not documento:
            raise ValueError("El nombre y el documento son obligatorios")
        self.nombre = nombre
        self.documento = documento
        self.cuenta_habilitada = cuenta_habilitada
        # un cliente tiene muchas ventas (1 a muchos)
        self.ventas = []

    def consultar_saldo(self) -> float:
        """Lo que debe de sus ventas fiadas."""
        return sum(v.saldo_pendiente for v in self.ventas if v.condicion == "fiado")

    def __str__(self):
        cuenta = "con cuenta corriente" if self.cuenta_habilitada else "sin cuenta corriente"
        return f"{self.nombre} ({self.documento}) - {cuenta}"


# Clase asociación entre Venta y Articulo: un renglón de la venta
class DetalleVenta:
    def __init__(self, articulo, cantidad: int):
        self.articulo = articulo
        self.cantidad = cantidad
        # precio de hoy: si mañana sube, esta venta no cambia
        self.precio_unitario = articulo.precio_venta

    def calcular_subtotal(self) -> float:
        return self.cantidad * self.precio_unitario

    def __str__(self):
        subtotal = self.calcular_subtotal()
        return f"{self.cantidad} x {self.articulo.nombre} a ${self.precio_unitario} = ${subtotal}"


class Venta:
    def __init__(self, numero: int):
        self.numero = numero
        # después pasa a "Confirmada" o "Cancelada"
        self.estado = "En curso"
        self.condicion = None  # contado o fiado, se elige al confirmar
        self.cliente = None
        self.detalles = []  # los renglones de la venta
        self.cobros = []  # los pagos que se hicieron

    def agregar_articulo(self, articulo, cantidad: int):
        if self.estado != "En curso":
            raise ValueError("La venta ya no se puede modificar")
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor a cero")
        if not articulo.activo:
            raise ValueError(f"{articulo.nombre} está dado de baja")
        # sumo lo que ya estaba en la venta de este artículo
        ya_en_la_venta = sum(d.cantidad for d in self.detalles if d.articulo is articulo)
        if ya_en_la_venta + cantidad > articulo.stock:
            raise ValueError(f"Stock insuficiente de {articulo.nombre}: hay {articulo.stock}")
        self.detalles.append(DetalleVenta(articulo, cantidad))

    def calcular_total(self) -> float:
        return sum(d.calcular_subtotal() for d in self.detalles)

    def confirmar(self, condicion: str, cliente=None):
        if self.estado != "En curso":
            raise ValueError("La venta ya no se puede modificar")
        if not self.detalles:
            raise ValueError("La venta no tiene artículos")
        if condicion not in ("contado", "fiado"):
            raise ValueError("La condición debe ser contado o fiado")
        if condicion == "fiado" and (cliente is None or not cliente.cuenta_habilitada):
            raise ValueError("Para vender fiado el cliente necesita la cuenta corriente habilitada")
        for detalle in self.detalles:  # el stock se descuenta recién acá
            detalle.articulo.actualizar_stock(-detalle.cantidad)
        self.condicion = condicion
        self.cliente = cliente
        if cliente is not None:
            cliente.ventas.append(self)
        self.estado = "Confirmada"

    def cancelar(self):
        if self.estado != "En curso":
            raise ValueError("Solo se puede cancelar una venta en curso")
        self.estado = "Cancelada"

    @property
    def saldo_pendiente(self) -> float:
        """Lo que falta cobrar. No se guarda, se calcula."""
        if self.estado != "Confirmada":
            return 0
        return self.calcular_total() - sum(c.importe for c in self.cobros)

    def __str__(self):
        quien = f" - {self.cliente.nombre}" if self.cliente else ""
        total = self.calcular_total()
        return f"Venta {self.numero} [{self.estado}]{quien} - total ${total} - debe ${self.saldo_pendiente}"


class Cobro:
    def __init__(self, venta, importe: float, medio_pago: str = "efectivo", efectivo_entregado: float = 0):
        if venta.estado != "Confirmada":
            raise ValueError("Solo se cobran ventas confirmadas")
        if medio_pago not in MEDIOS_DE_PAGO:
            raise ValueError(f"Medio de pago inválido: {MEDIOS_DE_PAGO}")
        if importe <= 0 or importe > venta.saldo_pendiente:
            raise ValueError(f"El importe debe estar entre 0 y lo que se debe (${venta.saldo_pendiente})")
        if venta.condicion == "contado" and importe != venta.saldo_pendiente:
            raise ValueError("Una venta al contado se cobra completa")
        if medio_pago == "efectivo" and efectivo_entregado < importe:
            raise ValueError("El efectivo entregado no alcanza")
        self.venta = venta
        self.importe = importe
        self.medio_pago = medio_pago
        self.efectivo_entregado = efectivo_entregado
        venta.cobros.append(self)  # la venta guarda sus cobros

    def calcular_vuelto(self) -> float:
        if self.medio_pago != "efectivo":
            return 0
        return self.efectivo_entregado - self.importe

    def __str__(self):
        texto = f"Cobro de ${self.importe} en {self.medio_pago} (venta {self.venta.numero})"
        if self.medio_pago == "efectivo":
            texto += f" - vuelto ${self.calcular_vuelto()}"
        return texto
