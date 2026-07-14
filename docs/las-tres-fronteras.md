# Las tres fronteras de calidad

Un pipeline de datos falla de maneras distintas en lugares distintos. Poner una sola
validación (por ejemplo, solo al final) deja pasar clases enteras de errores. Este repo
valida en tres fronteras, cada una especializada.

## Frontera 1 — Contrato de entrada

**Pregunta que responde:** ¿los datos que llegaron cumplen el tipo, dominio y unicidad que
esperamos, columna por columna?

**Atrapa:** un `amount` negativo, una `currency` fuera del set permitido, un `transaction_id`
duplicado, un `account_id` nulo, una fecha que no parsea, una columna de más.

**Por qué acá y no después:** *fail fast*. Si el archivo de entrada está roto, no tiene
sentido gastar transformación ni base. El error apunta a la fila y la regla exactas.

## Frontera 2 — Contrato de salida

**Pregunta que responde:** ¿la transformación produjo datos que respetan nuestras garantías?

**Atrapa:** bugs *nuestros*. Si alguien rompe el cálculo de `amount_ars` y empieza a producir
negativos, o si `signed_amount_ars` deja de respetar el signo de `type`, este contrato lo
frena antes de cargar.

**Por qué es un nivel separado:** la entrada valida lo que *recibimos*; la salida valida lo
que *entregamos*. Son responsabilidades distintas. Un pipeline puede recibir datos perfectos
y aun así corromperlos en la transformación.

## Frontera 3 — Integridad SQL

**Pregunta que responde:** con todos los datos ya cargados y relacionados, ¿se sostienen las
propiedades que involucran más de una fila o más de una tabla?

**Atrapa:**
- **Integridad referencial**: una transacción que referencia una cuenta inexistente.
- **Unicidad global**: duplicados que aparecen recién al juntar lotes.
- **Reconciliación**: que la suma de montos con signo cuadre con el control.

**Por qué un contrato de dataframe no alcanza:** Pandera valida una tabla a la vez. La
relación *entre* `transactions` y `accounts` —el tipo de bug más común y costoso en datos
reales— solo se ve cuando ambas están cargadas y se pueden cruzar con un `JOIN`.

## El ejemplo que lo resume

`transactions_orphan.csv` tiene una transacción con `account_id = "ACC-77"`.

- Frontera 1: **pasa**. `"ACC-77"` respeta el formato `^ACC-\d{2,}$`.
- Frontera 2: **pasa**. La transformación funciona sobre esa fila sin problema.
- Frontera 3: **falla**. `ACC-77` no existe en `accounts` → integridad referencial rota.

Sin la tercera frontera, ese dato entra a la base y rompe un reporte tres semanas después,
cuando ya nadie recuerda de dónde salió. Con ella, el quality gate lo frena hoy, con exit 1.
