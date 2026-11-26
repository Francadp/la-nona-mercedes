# La Nona Mercedes

Trabajo final de Programación II: aplicación de consola en Python para la venta en mostrador de *La Nona Mercedes – Panadería y Kiosco*.

Está basada en el diagrama de clases y de casos de uso del proyecto de Modelado de Sistemas de Cima, Conejeros y Boscatto.

## Estructura

```
.
├── nona/
│   ├── __init__.py
│   ├── models.py         # las clases: Articulo, Cliente, DetalleVenta, Venta y Cobro
│   ├── sistema.py        # los 4 casos de uso
│   ├── ordenamiento.py   # ordenamiento por inserción
│   └── datos_ejemplo.py  # artículos y clientes inventados para probar
├── tests/
│   ├── test_clases.py
│   └── test_casos_de_uso.py
├── main.py               # el menú
├── pytest.ini
├── pyproject.toml
└── uv.lock
```

| Caso de uso | Opción del menú |
|---|---|
| CU12 Gestionar artículos | 1 |
| CU03 Venta en mostrador | 2 |
| CU04 Registrar cobro | 3 |
| CU07 Existencias y alertas | 4 |

## Instalación

Hace falta tener uv instalado.

```bash
git clone <url-del-repo>
cd la-nona-mercedes
uv sync
```

## Correr el programa

```bash
uv run main.py
```

Al arrancar se cargan datos de ejemplo, así se puede probar sin cargar nada. Los datos no se guardan al cerrar.

## Tests

```bash
uv run pytest -v
```
