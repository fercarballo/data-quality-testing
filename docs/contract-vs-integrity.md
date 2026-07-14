# Pandera vs SQL: cuándo usar cada uno

Los dos validan datos, pero operan sobre unidades distintas. Elegir bien evita duplicar
esfuerzo y, sobre todo, evita huecos de cobertura.

## Contratos Pandera — validación *dentro* de una tabla

Pandera brilla validando la forma de **un** dataframe:

- Tipo de cada columna (`float`, `str`, `datetime`).
- Dominio de valores (`isin`, rangos, regex).
- Propiedades de columna (no-nulos, unicidad de esa columna).
- Invariantes de fila o de dataset expresables sobre esa tabla.

Ventajas: declarativo, se lee como documentación, corre en memoria, y el error dice fila +
regla. Es la herramienta ideal para las **fronteras de entrada y salida** de una transformación.

Límite: razona sobre una tabla por vez. No "ve" otras tablas.

## Checks SQL — validación *entre* filas y *entre* tablas

Hay propiedades que solo existen con los datos ya juntos y relacionados:

| Propiedad | Por qué necesita SQL |
|---|---|
| Integridad referencial | cruza dos tablas (`JOIN`) |
| Unicidad global tras un merge | requiere ver todo el conjunto cargado |
| Reconciliación de sumas | agrega (`GROUP BY`, `SUM`) sobre muchas filas |
| Consistencia temporal entre eventos | compara filas entre sí |

Patrón usado en este repo: **cada check es una consulta que devuelve las filas ofensoras**.
Cero filas = check OK. Es simple de leer, de extender y de depurar (corrés la query y ves
exactamente qué falló).

## Regla práctica

> Validá con **Pandera** todo lo que se pueda afirmar sobre una tabla aislada.
> Bajá a **SQL** para todo lo que involucre relaciones, agregaciones o el conjunto completo.

No es Pandera *o* SQL: es Pandera *y* SQL, cada uno en la frontera donde es más fuerte. Un
pipeline con contratos pero sin checks relacionales tiene un punto ciego enorme —
justamente donde se rompen los datos en producción.
