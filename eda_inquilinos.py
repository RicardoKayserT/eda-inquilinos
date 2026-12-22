# EDA de perfiles de inquilinos (Práctica 2 · Introducción a la Ciencia de Datos)
# Autor: Ricardo Kayser Tiburcio
#
# Versión en script del cuaderno PRACTICA_2_RicardoKayser.ipynb.
# Hace la misma limpieza y el mismo análisis (preguntas 1 a 20) y guarda las gráficas en figuras/.
# Uso: python eda_inquilinos.py   (desde la carpeta del proyecto)

import os
import unicodedata  # para quitar acentos en la pregunta 6

import matplotlib
matplotlib.use('Agg')  # guarda las gráficas en archivos sin abrir ventanas
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

os.makedirs('figuras', exist_ok=True)


def titulo(texto):
    print('\n' + '=' * 70 + '\n' + texto + '\n' + '=' * 70)


def guardar(nombre):
    plt.tight_layout()
    plt.savefig(os.path.join('figuras', nombre), dpi=120)
    plt.close()
    print(f'Gráfica guardada en figuras/{nombre}')


df = pd.read_csv('ds_inquilinos_v3.csv')  # cargo el archivo

# ---------------------------------------------------------------------
# A · Conocer los datos
# ---------------------------------------------------------------------
titulo('P1 · Tamaño y tipos')
print(df.shape)  # filas y columnas
df.info()  # tipo de dato de cada columna y cuantos no son nulos
# cuantos valores de presupuesto traen $ o comas (por eso no lo lee como numero)
print('Presupuestos con $ o comas:', df['presupuesto_renta'].str.contains(r'[\$,]', na=False).sum())

titulo('P2 · Nombres de columna')
print('Antes:', df.columns.tolist())
df.columns = df.columns.str.strip().str.lower()  # quito espacios y paso todo a minusculas
print('Después:', df.columns.tolist())

titulo('P3 · Faltantes reales')
faltantes = pd.DataFrame({
    'faltantes': df.isna().sum(),
    'porcentaje': (df.isna().mean() * 100).round(2)
}).sort_values('faltantes', ascending=False)
print('Total de faltantes:', df.isna().sum().sum())
print(faltantes)

titulo('P4 · Faltantes disfrazados')
disfrazados = ['?', '-', 'sin dato']  # valores que en realidad son faltantes pero pandas no los detecta
for v in disfrazados:
    print(repr(v), (df == v).sum().sum())  # cuantos hay de cada uno
conteo = df.isin(disfrazados).sum()  # en que columnas aparecen
print(conteo[conteo > 0])
df = df.replace(disfrazados, np.nan)  # los cambio a NaN para que cuenten como faltantes

titulo('P5 · Duplicados')
print('Filas duplicadas exactas:', df.duplicated().sum())
sin_dup = df.drop_duplicates()  # quito los exactos solo en una copia
ids_rep = sin_dup['id_inquilino'].duplicated(keep=False)
print('IDs repetidos con datos distintos:', sin_dup.loc[ids_rep, 'id_inquilino'].nunique())

# ---------------------------------------------------------------------
# B · Limpieza
# ---------------------------------------------------------------------
titulo('P6 · Textos inconsistentes')
# columnas de texto (todo lo que no es numero), sin presupuesto porque ese se arregla en la 8
cols_texto = df.select_dtypes(exclude='number').columns.drop('presupuesto_renta')
antes = df[cols_texto].nunique()


def normalizar(texto):
    # minusculas, sin espacios de mas y sin acentos (primero arreglo el ma√±ana)
    if pd.isna(texto):
        return texto
    texto = str(texto).replace('√±', 'ñ').strip().lower()
    texto = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode('utf-8')
    return texto


for col in cols_texto:
    df[col] = df[col].map(normalizar)
print(pd.DataFrame({'antes': antes, 'despues': df[cols_texto].nunique()}))

titulo('P7 · Valores fuera de catálogo')
catalogo = {
    'horario': ['manana', 'noche'],
    'ritmo': ['madrugador', 'nocturno'],
    'nivel_educativo': ['primaria', 'secundaria', 'universitaria'],
    'mascotas': ['con mascotas', 'sin mascotas'],
    'comida': ['cocinar', 'pedir comida'],
    'orden': ['ordenada', 'relajada'],
    'musica_tipo': ['reggaeton', 'pop', 'rock', 'clasica'],
    'plan_perfecto': ['casa', 'salir'],
}
for col in ['animacion', 'cine', 'leer', 'deporte', 'dieta', 'fumador', 'visitas', 'musica_alta', 'instrumento']:
    catalogo[col] = ['si', 'no']  # las de si/no tienen el mismo catalogo
for col, validos in catalogo.items():
    fuera = df.loc[df[col].notna() & ~df[col].isin(validos), col]
    if len(fuera) > 0:
        print(col, '->', fuera.value_counts().to_dict())
# regueton es error de escritura, maestria la junto con universitaria y salsa la paso a NaN
df['musica_tipo'] = df['musica_tipo'].replace({'regueton': 'reggaeton', 'salsa': np.nan})
df['nivel_educativo'] = df['nivel_educativo'].replace({'maestria': 'universitaria'})
total_fuera = sum((df[col].notna() & ~df[col].isin(validos)).sum() for col, validos in catalogo.items())
print('Valores fuera de catalogo después de corregir:', total_fuera)

titulo('P8 · Presupuesto como número')
pres = df['presupuesto_renta']
print('Valores con $ o comas:', pres.str.contains(r'[\$,]', na=False).sum())
nan_antes = pres.isna().sum()
df['presupuesto_renta'] = pd.to_numeric(pres.str.replace(r'[\$,]', '', regex=True), errors='coerce')
print('Tipo:', df['presupuesto_renta'].dtype)
print('NaN antes:', nan_antes, '| NaN despues:', df['presupuesto_renta'].isna().sum())

titulo('P9 · Valores atípicos e imposibles')
edad_imp = (df['edad'] < 18) | (df['edad'] > 70)
sueno_imp = (df['horas_sueno'] < 3) | (df['horas_sueno'] > 12)
print('Edades imposibles:', edad_imp.sum())
print('Horas de sueno imposibles:', sueno_imp.sum())
p = df['presupuesto_renta']
q1, q3 = p.quantile(0.25), p.quantile(0.75)
iqr = q3 - q1
atipicos = (p < q1 - 1.5 * iqr) | (p > q3 + 1.5 * iqr)  # cerca normal
extremos = (p < q1 - 3 * iqr) | (p > q3 + 3 * iqr)      # cerca lejana
print(f'Q1 = {q1:,.0f} | Q3 = {q3:,.0f} | IQR = {iqr:,.0f}')
print('Atipicos 1.5xIQR:', atipicos.sum(), '| Extremos 3xIQR:', extremos.sum())
# solo mando a NaN los imposibles y los extremos, se imputan en la 10
df.loc[edad_imp, 'edad'] = np.nan
df.loc[sueno_imp, 'horas_sueno'] = np.nan
df.loc[extremos, 'presupuesto_renta'] = np.nan

titulo('P10 · Duplicados e imputación')
filas_antes = len(df)
df = df.drop_duplicates()  # quito filas identicas
df = df.drop_duplicates(subset='id_inquilino', keep='first').reset_index(drop=True)  # si el id se repite dejo el primero
# numericas con mediana y categoricas con moda
for col in ['edad', 'presupuesto_renta', 'horas_sueno']:
    df[col] = df[col].fillna(df[col].median())
for col in cols_texto:
    df[col] = df[col].fillna(df[col].mode()[0])
print('Filas eliminadas:', filas_antes - len(df))
print('Filas finales:', len(df), '| Columnas:', df.shape[1])
print('Faltantes que quedan:', df.isna().sum().sum())

# ---------------------------------------------------------------------
# C · Análisis univariado
# ---------------------------------------------------------------------
titulo('P11 · Hábitos en porcentaje')
habitos = pd.Series({
    'Fuma': (df['fumador'] == 'si').mean() * 100,
    'Tiene mascotas': (df['mascotas'] == 'con mascotas').mean() * 100,
    'Prefiere quedarse en casa': (df['plan_perfecto'] == 'casa').mean() * 100,
}).round(2)
print(habitos)

titulo('P12 · Música')
musica = df['musica_tipo'].value_counts()
musica_pct = df['musica_tipo'].value_counts(normalize=True).mul(100).round(2)
print(pd.DataFrame({'conteo': musica, 'porcentaje': musica_pct}))
ax = musica.plot(kind='bar', color='#257de0', figsize=(8, 4.5))
ax.bar_label(ax.containers[0], labels=[f'{v}%' for v in musica_pct])
plt.title('Tipo de música preferida por los inquilinos')
plt.xlabel('Tipo de música')
plt.ylabel('Número de inquilinos')
plt.xticks(rotation=0)
guardar('p12_musica.png')

titulo('P13 · Nivel educativo')
orden_edu = ['primaria', 'secundaria', 'universitaria']
edu = df['nivel_educativo'].value_counts().reindex(orden_edu)
edu_pct = df['nivel_educativo'].value_counts(normalize=True).mul(100).round(2).reindex(orden_edu)
print(pd.DataFrame({'conteo': edu, 'porcentaje': edu_pct}))
ax = edu.plot(kind='bar', color='#257de0', figsize=(7, 4.5))
ax.bar_label(ax.containers[0], labels=[f'{v}%' for v in edu_pct])
plt.title('Distribución del nivel educativo')
plt.xlabel('Nivel educativo')
plt.ylabel('Número de inquilinos')
plt.xticks(rotation=0)
guardar('p13_nivel_educativo.png')

titulo('P14 · Estadísticos de las numéricas')
num = ['edad', 'presupuesto_renta', 'horas_sueno']
estadisticos = df[num].agg(['mean', 'median', 'std', 'min', 'max']).T.round(2)
estadisticos['asimetria'] = df[num].skew().round(2)
print(estadisticos)
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
nombres = {'edad': 'Edad (años)', 'presupuesto_renta': 'Presupuesto de renta ($)', 'horas_sueno': 'Horas de sueño'}
cajones = {'edad': range(18, 72, 2), 'presupuesto_renta': 30, 'horas_sueno': 30}
for ax, col in zip(axes, num):
    ax.hist(df[col], bins=cajones[col], color='#257de0', edgecolor='white')
    ax.axvline(df[col].mean(), color='#f47230', linestyle='--', linewidth=2, label='Media')
    ax.axvline(df[col].median(), color='#191919', linestyle=':', linewidth=2, label='Mediana')
    ax.set_title(f'Distribución de {nombres[col].split(" (")[0].lower()}')
    ax.set_xlabel(nombres[col])
    ax.set_ylabel('Número de inquilinos')
    ax.legend()
guardar('p14_histogramas.png')

titulo('P15 · Grupos de edad')
df['grupo_edad'] = pd.cut(df['edad'], bins=[17, 25, 35, 50, 70], labels=['18-25', '26-35', '36-50', '51-70'])
grupos = df['grupo_edad'].value_counts().sort_index()
grupos_pct = df['grupo_edad'].value_counts(normalize=True).sort_index().mul(100).round(2)
print(pd.DataFrame({'conteo': grupos, 'porcentaje': grupos_pct}))
ax = grupos.plot(kind='bar', color='#257de0', figsize=(7, 4.5))
ax.bar_label(ax.containers[0], labels=[f'{v}%' for v in grupos_pct])
plt.title('Inquilinos por grupo de edad')
plt.xlabel('Grupo de edad (años)')
plt.ylabel('Número de inquilinos')
plt.xticks(rotation=0)
guardar('p15_grupos_edad.png')

# ---------------------------------------------------------------------
# D · Análisis bivariado
# ---------------------------------------------------------------------
titulo('P16 · Ritmo y tabaco')
print(pd.crosstab(df['ritmo'], df['fumador'], normalize='index').mul(100).round(2))

titulo('P17 · Presupuesto y escolaridad')
print(df.groupby('nivel_educativo')['presupuesto_renta'].agg(['mean', 'median', 'count']).round(0))
plt.figure(figsize=(8, 5))
sns.boxplot(data=df, x='nivel_educativo', y='presupuesto_renta', order=orden_edu, color='#84b9f3')
plt.title('Presupuesto de renta por nivel educativo')
plt.xlabel('Nivel educativo')
plt.ylabel('Presupuesto de renta ($)')
guardar('p17_presupuesto_escolaridad.png')

titulo('P18 · Sueño y ritmo')
print(df.groupby('ritmo')['horas_sueno'].agg(['mean', 'median', 'std']).round(2))
plt.figure(figsize=(7, 5))
sns.violinplot(data=df, x='ritmo', y='horas_sueno', hue='ritmo', order=['madrugador', 'nocturno'],
               hue_order=['madrugador', 'nocturno'], palette=['#257de0', '#f47230'], legend=False)
plt.title('Horas de sueño de madrugadores y nocturnos')
plt.xlabel('Ritmo')
plt.ylabel('Horas de sueño')
guardar('p18_sueno_ritmo.png')

titulo('P19 · Probabilidad condicional')
tabla_inst = pd.crosstab(df['instrumento'], df['musica_alta'], normalize='index').mul(100).round(2)
print(tabla_inst)
print(f"P(musica alta | toca instrumento) = {tabla_inst.loc['si', 'si']}%")
print(f"P(musica alta | no toca instrumento) = {tabla_inst.loc['no', 'si']}%")

# ---------------------------------------------------------------------
# E · Asociación y correlación
# ---------------------------------------------------------------------
titulo('P20 · Correlación')
corr = df[num].corr()
print(corr.round(3))
plt.figure(figsize=(6.5, 5))
sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm', vmin=-1, vmax=1, square=True)
plt.title('Correlación entre edad, presupuesto y horas de sueño')
plt.xlabel('Variable')
plt.ylabel('Variable')
guardar('p20_correlacion.png')


# ---------------------------------------------------------------------
# F · Pregunta propia (Práctica 3)
# ---------------------------------------------------------------------
titulo('P21 · Presupuesto por grupo de edad')
# En la P20 la correlación edad-presupuesto fue la más alta (0.16) pero débil.
# Aquí reviso si ese aumento se ve al comparar la mediana del presupuesto por grupo de edad (de la P15).
p21 = df.groupby('grupo_edad', observed=True)['presupuesto_renta'].agg(['median', 'mean', 'count']).round(0)
print(p21)
print('Diferencia de mediana entre 51-70 y 18-25:', p21.loc['51-70', 'median'] - p21.loc['18-25', 'median'])

ax = p21['median'].plot(kind='bar', color='#257de0', figsize=(7, 4.5))
ax.bar_label(ax.containers[0], labels=[f'${v:,.0f}' for v in p21['median']])
plt.title('Presupuesto de renta mediano por grupo de edad')
plt.xlabel('Grupo de edad (años)')
plt.ylabel('Presupuesto de renta mediano ($)')
plt.xticks(rotation=0)
guardar('p21_presupuesto_grupo_edad.png')
