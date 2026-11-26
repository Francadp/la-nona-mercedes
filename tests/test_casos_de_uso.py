"""Al menos un test por caso de uso."""
import pytest
from nona.sistema import SistemaNonaMercedes
from nona.datos_ejemplo import cargar_datos_ejemplo

COMERCIO = "20304445556"  # tiene cuenta corriente
CONSUMIDOR = "30111222"  # no tiene cuenta corriente


@pytest.fixture()
def sistema():
    """Un sistema nuevo para cada test."""
    return cargar_datos_ejemplo(SistemaNonaMercedes())


# CU12 Gestionar artículos
def test_cu12_listar_ordenado_por_precio(sistema):
    precios = [a.precio_venta for a in sistema.listar_articulos("precio")]
    assert precios == [450, 500, 1200, 1600, 3200]


def test_cu12_codigo_repetido_y_baja(sistema):
    with pytest.raises(ValueError):
        sistema.alta_articulo("KIO01", "Otro", "Kiosco", 100, 1, 1)
    sistema.baja_articulo("KIO01")
    assert "KIO01" not in [a.codigo for a in sistema.listar_articulos()]


# CU03 Venta en mostrador
def test_cu03_venta_al_contado(sistema):
    venta = sistema.iniciar_venta()
    sistema.agregar_item(venta, "FAC01", 12)
    sistema.confirmar_venta(venta, "contado")
    assert venta.calcular_total() == 5400 and sistema.articulos["FAC01"].stock == 28


def test_cu03_no_se_vende_sin_stock(sistema):
    venta = sistema.iniciar_venta()
    with pytest.raises(ValueError):
        sistema.agregar_item(venta, "KIO02", 10)  # hay 3


def test_cu03_mismo_articulo_dos_veces_respeta_el_stock(sistema):
    venta = sistema.iniciar_venta()
    sistema.agregar_item(venta, "KIO02", 2)  # hay 3
    with pytest.raises(ValueError):
        sistema.agregar_item(venta, "KIO02", 2)  # 2 + 2 = 4, no alcanza
    sistema.confirmar_venta(venta, "contado")
    assert sistema.articulos["KIO02"].stock == 1


def test_cu03_fiado_solo_con_cuenta_habilitada(sistema):
    venta = sistema.iniciar_venta()
    sistema.agregar_item(venta, "KIO01", 2)
    with pytest.raises(ValueError):
        sistema.confirmar_venta(venta, "fiado", CONSUMIDOR)
    sistema.confirmar_venta(venta, "fiado", COMERCIO)
    assert sistema.buscar_cliente(COMERCIO).consultar_saldo() == 2400


# CU04 Registrar cobro
def test_cu04_pago_parcial_de_una_venta_fiada(sistema):
    venta = sistema.iniciar_venta()
    sistema.agregar_item(venta, "KIO01", 3)  # $3600
    sistema.confirmar_venta(venta, "fiado", COMERCIO)
    sistema.registrar_cobro(venta, 2000, "efectivo", 2000)
    assert venta.saldo_pendiente == 1600


def test_cu04_no_se_cobra_de_mas(sistema):
    venta = sistema.iniciar_venta()
    sistema.agregar_item(venta, "KIO01", 1)
    sistema.confirmar_venta(venta, "contado")
    with pytest.raises(ValueError):
        sistema.registrar_cobro(venta, 5000, "transferencia")


# CU07 Existencias y alertas
def test_cu07_alertas_de_la_mas_urgente_a_la_menos(sistema):
    # a la gaseosa le faltan 3 y al vigilante 2
    assert [a.codigo for a in sistema.alertas_de_stock()] == ["KIO02", "FAC02"]


def test_cu07_consultar_existencias(sistema):
    assert sistema.consultar_existencias("pan01") == 6
