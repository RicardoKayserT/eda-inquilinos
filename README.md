# EDA de inquilinos

Análisis exploratorio de datos (EDA) de **12,170 perfiles de inquilinos** que buscan compañero de departamento.
Práctica 2 de *Introducción a la Ciencia de Datos* (Maestría en Ciencia de Datos, Universidad Cristóbal Colón).

**Autor:** Ricardo Kayser Tiburcio

## Datos

`ds_inquilinos_v3.csv`: 12,170 filas y 21 columnas (hábitos, ritmo, música, nivel educativo, presupuesto de renta, horas de sueño, etc.).
El archivo trae ruido a propósito: faltantes reales y disfrazados, textos inconsistentes, duplicados y valores imposibles.

## Contenido

| Archivo | Qué es |
|---|---|
| `eda_inquilinos.py` | Script con la limpieza y el análisis (preguntas 1 a 20); guarda las gráficas en `figuras/` |
| `PRACTICA_2_RicardoKayser.ipynb` | Cuaderno original de Colab con las respuestas documentadas |
| `ds_inquilinos_v3.csv` | Datos originales |
| `figuras/` | Gráficas generadas por el script |

## Cómo reproducirlo

```bash
pip install pandas numpy matplotlib seaborn
python eda_inquilinos.py
```

## Limpieza (resumen)

- 3 nombres de columna con espacios o mayúsculas corregidos.
- 365 faltantes disfrazados (`?`, `-`, `sin dato`) convertidos a NaN.
- Textos normalizados (minúsculas, sin acentos, sin espacios; corrección de `ma√±ana`).
- 376 presupuestos escritos como texto (`$12,400`) convertidos a número.
- Edades y horas de sueño imposibles y presupuestos extremos (3 × IQR) convertidos a NaN.
- 170 filas eliminadas (150 duplicadas exactas y 20 `id_inquilino` repetidos): quedan **12,000 filas** sin faltantes tras imputar (mediana en numéricas, moda en categóricas).

## Hallazgos principales

1. **El ritmo es lo que más separa a los inquilinos:** los nocturnos fuman más del doble (66 % contra 31 %) y duermen unos 35 minutos menos.
2. **Tocar un instrumento casi siempre viene con música alta** (73 % contra 32 %).
3. **El presupuesto sube con la escolaridad:** mediana de 8,000 con primaria y 9,900 con universidad.
4. Entre las variables numéricas casi no hay correlación (la más alta, edad–presupuesto, es 0.16).

## Uso de IA generativa

Se usó Claude como apoyo para convertir el cuaderno en script y organizar el repositorio; los resultados se verificaron contra el cuaderno original.
