# Diccionario de datos

## Fuente

| Campo | Valor |
|---|---|
| Conjunto | Resultados únicos Saber 11 |
| Publicador | ICFES · datos.gov.co |
| URL | <https://www.datos.gov.co/d/kgxf-xxbe> |
| API | <https://www.datos.gov.co/resource/kgxf-xxbe.json> |
| Corte usado | `periodo = "20221"` |
| Registros | 20.049 |
| Licencia | Términos de uso de datos.gov.co; datos públicos y anonimizados |

El pipeline descarga el corte mediante una consulta SoQL reproducible
(`$select`, `$where`, `$order=:id`, `$limit`). `dvc.lock` fija el hash del CSV
resultante.

## Variable objetivo

| Variable | Tipo | Definición |
|---|---|---|
| `punt_global` | numérica (92–476) | Puntaje global original de Saber 11 |
| `alto_desempeno` | binaria | `1` si `punt_global >= 300`; `0` en caso contrario |

El umbral de 300 es una **decisión de diseño del taller**, no una categoría
oficial del ICFES. Se eligió porque divide el corte en 45,1% / 54,9%, una
proporción apta para clasificación.

## Variables de entrada

| Variable | Tipo | Valores observados | Uso |
|---|---|---|---|
| `cole_area_ubicacion` | categórica | URBANO, RURAL | Contexto del colegio |
| `cole_calendario` | categórica | A, B, OTRO | Calendario escolar |
| `cole_caracter` | categórica | ACADÉMICO, TÉCNICO, TÉCNICO/ACADÉMICO, NO APLICA, Sin dato | Énfasis |
| `cole_jornada` | categórica | COMPLETA, MAÑANA, TARDE, NOCHE, SABATINA, UNICA | Jornada |
| `cole_naturaleza` | categórica | OFICIAL, NO OFICIAL | Sector |
| `estu_genero` | categórica | F, M | Género reportado |
| `fami_educacionmadre` | categórica ordinal | Ninguno … Postgrado, No sabe, Sin dato | Nivel educativo |
| `fami_educacionpadre` | categórica ordinal | Ninguno … Postgrado, No sabe, Sin dato | Nivel educativo |
| `fami_estratovivienda` | categórica ordinal | Estrato 1–6, Sin Estrato, Sin dato | Estrato |
| `fami_personashogar` | categórica ordinal | 1 a 2 … 9 o más, Sin dato | Tamaño del hogar |
| `fami_tienecomputador` | binaria | Si, No, Sin dato | Recursos |
| `fami_tieneinternet` | binaria | Si, No, Sin dato | Conectividad |

## Variables derivadas

| Variable | Cálculo | Motivo |
|---|---|---|
| `estrato` | dígito de `fami_estratovivienda`; “Sin Estrato” → 0 | Orden numérico |
| `educacion_madre_nivel` | mapa 0–8 de `fami_educacionmadre` | Ordinal interpretable |
| `educacion_padre_nivel` | mapa 0–8 de `fami_educacionpadre` | Ordinal interpretable |
| `personas_hogar` | punto medio del rango | Numérico |
| `tiene_computador` | `Si` → 1, otro → 0 | Binaria |
| `tiene_internet` | `Si` → 1, otro → 0 | Binaria |

Los valores faltantes o vacíos se convierten en `"Sin dato"` para las
categóricas y en `NaN` para las ordinales; el `Pipeline` imputa con la mediana.

## Exclusiones deliberadas

- `punt_matematicas`, `punt_lectura_critica` y demás puntajes por área: son
  componentes del target y producirían **fuga de información**.
- Identificadores, nombres de institución y variables geográficas detalladas: no
  aportan al ejercicio y aumentan el riesgo de reidentificación.
- `periodo`: constante en el corte; no se usa como feature.

## Limitaciones

- El corte 2022-1 no es una muestra aleatoria de todo el país.
- Las variables describen contexto, no causas. El modelo no explica por qué un
  estudiante obtiene un puntaje.
- La etiqueta “alto” es una convención del taller.
- El conjunto puede contener sesgos históricos asociados a estrato, territorio y
  tipo de colegio. Revisa `docs/architecture.md` antes de reutilizarlo.
