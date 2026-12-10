# rank-delta

CLI en Python (solo librería estándar) que compara dos exportaciones de posiciones de keywords, del tipo que sale de un rank tracker como el de SE Ranking, y resume qué cambió. **Es un proyecto de práctica**: no se conecta a ninguna API ni tiene relación oficial con SE Ranking.

## Qué hace

1. Lee dos CSV (`keyword,position[,volume][,url]`) y valida columnas y valores.
2. Clasifica cada keyword: subió, bajó, igual, nueva o perdida, y muestra los mayores movimientos.
3. Detecta qué keywords entran o salen del top 10.
4. Calcula una visibilidad estimada (volumen × CTR por posición). La curva de CTR es una aproximación fija del código, no un dato medido.
5. Muestra la visibilidad por URL, antes y después. Con `--json` imprime todo en JSON.

## Cómo correrlo

Requiere Python 3.9 o superior.

```
python3 -m rank_delta ejemplos/antes.csv ejemplos/despues.csv --top 3
python3 -m rank_delta ejemplos/antes.csv ejemplos/despues.csv --json
```

Si un archivo no existe o está mal formado, imprime el error y sale con código 2.

## Tests

```
python3 -m unittest discover -s tests -t .
```

Los CSV de `ejemplos/` son datos inventados.
