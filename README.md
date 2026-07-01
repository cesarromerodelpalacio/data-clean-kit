# Data Clean Kit

Limpia y fusiona hojas **CSV/Excel** en local: quita **duplicados**, normaliza
(espacios, mayus/minus), elimina **filas y columnas vacias** y **une varios CSV**
en uno. Determinista y sin subir tus datos a ninguna nube.

Hecho por **Cesar Romero del Palacio** · Licencia MIT · datos de ejemplo sinteticos.

## Uso

```bash
pip install -e .
# Limpiar un archivo (dedupe por toda la fila, trim, quita vacios)
cleankit examples/dirty.csv --excel
# Dedupe por columnas clave
cleankit datos.csv --dedupe-by email --dedupe-by city
# Fusionar todos los CSV/Excel de una carpeta y limpiar
cleankit ./carpeta_con_hojas -o outputs
```

## Desarrollo
```bash
pip install -e ".[dev]"
pytest -v
```
