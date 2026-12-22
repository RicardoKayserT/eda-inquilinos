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

## Pregunta 21

**¿El presupuesto de renta cambia según el grupo de edad?**

En la pregunta 20 la correlación entre edad y presupuesto fue la más alta (0.16), pero débil. Para verlo de forma más clara comparé la mediana del presupuesto por grupo de edad:

| Grupo de edad | Mediana | Media | Inquilinos |
|---|---|---|---|
| 18-25 | 8,700 | 8,629 | 2,259 |
| 26-35 | 9,300 | 9,251 | 4,685 |
| 36-50 | 9,500 | 9,538 | 4,246 |
| 51-70 | 9,400 | 9,549 | 810 |

**Respuesta:** sí, aunque poco. Los más jóvenes (18-25) tienen la mediana más baja (**8,700**) y a partir de los 26 años sube a **9,300-9,500**; después de los 50 ya no sigue subiendo. La diferencia entre el grupo más joven y el mayor es de solo **700 pesos**, lo que confirma que la relación es débil: la edad influye menos en el presupuesto que el nivel educativo (pregunta 17).

![Presupuesto mediano por grupo de edad](figuras/p21_presupuesto_grupo_edad.png)
