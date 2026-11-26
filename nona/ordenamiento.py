"""Ordenamiento por inserción. `clave` dice por qué ordenar, por ejemplo: lambda a: a.precio_venta"""


def ordenar_por_insercion(elementos, clave):
    lista = list(elementos)  # copio para no tocar la original
    for i in range(1, len(lista)):
        actual = lista[i]
        j = i
        while j > 0 and clave(lista[j - 1]) > clave(actual):
            lista[j] = lista[j - 1]  # corro el mayor a la derecha
            j -= 1
        lista[j] = actual  # inserto en su lugar
    return lista
