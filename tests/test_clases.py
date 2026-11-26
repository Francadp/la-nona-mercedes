"""Al menos un test por clase."""
import pytest
from nona.models import Articulo, Cliente, DetalleVenta, Venta, Cobro
from nona.ordenamiento import ordenar_por_insercion


def test_articulo_descuenta_stock():
    articulo = Articulo("A1", "Medialuna", "Facturas", 450, 10, 2)  # Arrange
    articulo.actualizar_stock(-3)  # Act
    assert articulo.stock == 7  # Assert


def test_articulo_no_permite_stock_negativo_ni_precio_invalido():
    articulo = Articulo("A1", "Medialuna", "Facturas", 450, 2, 1)
    with pytest.raises(ValueError):
        articulo.actualizar_stock(-5)
    with pytest.raises(ValueError):
        Articulo("A2", "Pan", "Panadería", 0)
    with pytest.raises(TypeError):
        Articulo("A3", "Pan", "Panadería", "cien")


def test_cliente_sin_compras_no_debe_nada():
    cliente = Cliente("Ana", "123")
    assert cliente.consultar_saldo() == 0 and cliente.cuenta_habilitada is False


def test_detalle_venta_conserva_el_precio_del_momento():
    articulo = Articulo("A1", "Medialuna", "Facturas", 450, 10)
    detalle = DetalleVenta(articulo, 2)
    articulo.precio_venta = 600  # el precio sube después
    assert detalle.calcular_subtotal() == 900  # la venta no cambia


def test_venta_descuenta_stock_recien_al_confirmar():
    articulo = Articulo("A1", "Medialuna", "Facturas", 450, 10)
    venta = Venta(1)
    venta.agregar_articulo(articulo, 4)
    assert articulo.stock == 10  # todavía no
    venta.confirmar("contado")
    assert articulo.stock == 6 and venta.calcular_total() == 1800


def test_cobro_en_efectivo_calcula_el_vuelto():
    venta = Venta(1)
    venta.agregar_articulo(Articulo("A1", "Alfajor", "Kiosco", 1200, 5), 1)
    venta.confirmar("contado")
    cobro = Cobro(venta, 1200, "efectivo", efectivo_entregado=2000)
    assert cobro.calcular_vuelto() == 800 and venta.saldo_pendiente == 0


def test_ordenamiento_por_insercion():
    assert ordenar_por_insercion([5, 2, 4, 1], lambda x: x) == [1, 2, 4, 5]
    assert ordenar_por_insercion([], lambda x: x) == []
