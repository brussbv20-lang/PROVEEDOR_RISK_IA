# PROVEEDOR RISK AI
## Informe académico de desarrollo y evaluación de una aplicación de Machine Learning

**Asignatura:** Desarrollo de Aplicación ML  
**Caso de estudio:** Antecedentes sancionatorios de proveedores del Estado – GORELL  
**Ámbito geográfico:** Gobierno Regional de La Libertad, Perú  
**Fecha de corte del conjunto analizado:** 29 de mayo de 2024  
**Integrantes:** [Completar]  
**Docente:** [Completar]  
**Institución:** [Completar]  
**Fecha de presentación:** [Completar]

> **Nota de integridad académica:** este informe diferencia los resultados descriptivos ya obtenidos de las evaluaciones que todavía requieren etiquetas validadas o mediciones ejecutadas. No se inventan métricas de modelos ni tiempos de ejecución. Los campos señalados como pendientes deben completarse cuando se ejecute la evaluación supervisada con la base validada.

---

## 1. Introducción

La contratación pública requiere información confiable para identificar antecedentes relevantes y apoyar la evaluación de proveedores. Los registros de sanciones contienen información histórica sobre resoluciones, periodos, infracciones y, en algunos casos, multas. Sin embargo, estos datos suelen presentar valores faltantes, descripciones textuales heterogéneas, registros de continuación y diferencias entre proveedores con uno o varios antecedentes.

PROVEEDOR RISK AI es una aplicación web orientada a organizar y analizar esos antecedentes. El caso utiliza registros del Tribunal de Contrataciones del Estado asociados al ámbito del Gobierno Regional de La Libertad (GORELL). La solución combina dos funciones: (1) consulta y análisis histórico de antecedentes por proveedor y (2) clasificación asistida del tipo de infracción a partir de su descripción.

El proyecto considera tres algoritmos obligatorios: Árbol de Decisión, Random Forest y Support Vector Machine (SVM). La comparación no debe reducirse a la exactitud: también debe considerar precisión, recall, F1, coste temporal, explicabilidad, robustez y viabilidad de despliegue.

**Alcance y cautela:** el conjunto disponible contiene antecedentes sancionatorios. No contiene una muestra representativa de proveedores sancionados y no sancionados. Por ello, el sistema no estima la probabilidad de que un proveedor incumpla en el futuro ni debe utilizarse como mecanismo autónomo para excluir proveedores. Sus indicadores son descriptivos e históricos y requieren revisión humana.

## 2. Tarea a realizar

Desarrollar y documentar una aplicación de Machine Learning que:

1. Describa y prepare el dataset real, documentando calidad, dimensiones, campos, datos faltantes y decisiones de limpieza.
2. Compare Árbol de Decisión, Random Forest y SVM mediante métricas de clasificación, tiempos y explicabilidad.
3. Analice la sensibilidad de los modelos ante datos degradados o diferentes de los usados durante el entrenamiento, incluyendo un escenario conceptual de pérdida del 30% de la variable principal.
4. Justifique la arquitectura de producción considerando presupuesto, hardware, seguridad, privacidad, explicabilidad y límites del conjunto de datos.
5. Proporcione una interfaz para consultar antecedentes, visualizar indicadores y revisar las clasificaciones propuestas.

## 3. Solución propuesta

### 3.1. Enfoque funcional

La solución adopta el enfoque combinado (opción C):

- **Análisis histórico:** agrupa antecedentes por RUC y permite observar recurrencia, tipos de infracción, resoluciones y periodos.
- **Clasificación de infracciones:** utiliza el texto de la descripción para proponer una categoría normalizada.
- **Revisión humana:** permite distinguir las etiquetas automáticas de las etiquetas jurídicamente validadas.
- **Trazabilidad:** conserva la resolución y el registro de origen para que la clasificación pueda revisarse.

Las categorías propuestas en el trabajo de preparación incluyen presentación de documentación falsa o adulterada, presentación de información inexacta, contratación estando impedido, resolución contractual, incumplimiento relacionado con la oferta, categorías mixtas y casos que requieren revisión.

### 3.2. Arquitectura tecnológica

| Capa | Tecnología | Responsabilidad |
|---|---|---|
| Repositorio | GitHub | Código fuente, control de versiones y CI |
| Frontend | React, TypeScript y Vite | Interfaz, formularios, paneles y visualización |
| Backend | Python y FastAPI | API REST, autenticación y lógica de negocio |
| Persistencia | PostgreSQL en Supabase | Usuarios, proveedores, sanciones y auditoría |
| Despliegue frontend | Vercel | Publicación de la aplicación web |
| Despliegue backend | Render | Ejecución de la API |
| Machine Learning | scikit-learn | Preprocesamiento, entrenamiento y evaluación |
| Migraciones | Alembic | Evolución controlada del esquema de base de datos |

La configuración separa los secretos del código mediante variables de entorno. La API utiliza autenticación basada en tokens, control de acceso por roles, limitación de intentos de inicio de sesión y configuración explícita de orígenes CORS.

### 3.3. Flujo de datos

1. Ingreso de los registros fuente.
2. Validación de estructura, RUC, fechas y campos.
3. Separación de registros principales y continuaciones.
4. Normalización de descripciones y preparación de categorías propuestas.
5. Revisión humana de las etiquetas.
6. División de entrenamiento y prueba agrupada por RUC.
7. Ajuste de TF-IDF y entrenamiento de los tres algoritmos.
8. Evaluación comparativa y análisis de robustez.
9. Publicación controlada del modelo y consulta desde la aplicación.

---

## 4. Fase 1: Preprocesamiento del dataset

### 4.1. Fuente y descripción

El caso trabaja con archivos CSV preparados a partir de registros de sanciones del Tribunal de Contrataciones del Estado. El archivo de registros principales limpios incluye campos de identificación del registro y del proveedor, resolución, periodo, condición, fechas, duración, infracción, monto de multa y ubicación territorial. También incorpora columnas derivadas para validación y control de calidad.

La fecha de corte registrada en el dataset es **2024-05-29**. El análisis se concentra en el ámbito GORELL y principalmente en registros de La Libertad.

### 4.2. Dimensiones y calidad observada

El diagnóstico del archivo original identificó los siguientes valores:

| Indicador | Resultado del diagnóstico |
|---|---:|
| Filas del archivo original | 4,122 |
| Columnas originales | 16 |
| Registros principales | 2,981 |
| Filas de continuación | 1,140 |
| Fila completamente vacía | 1 |
| RUC únicos en el archivo original | 2,317 |
| Descripciones de infracción disponibles | 4,108 |
| Descripciones faltantes | 14 |
| Resoluciones distintas | 2,555 |
| Combinaciones RUC–resolución duplicadas detectadas | 6 |
| Registros principales con multa faltante | 92.85% |
| Registros con multa numérica | 213 |
| Proveedores con más de un antecedente | 333 |
| Máximo de antecedentes para un proveedor | 30 |
| Fechas de inicio válidas | 2,968 |

Estos valores corresponden al diagnóstico realizado sobre el archivo original y sus registros principales. No deben sumarse o compararse como si fueran conjuntos independientes sin considerar la distinción entre filas principales y de continuación.

### 4.3. Campos relevantes

| Campo | Tipo / uso | Tratamiento |
|---|---|---|
| ITEM | Identificador de fila | Conservar para trazabilidad; no usar como predictor |
| RAZON SOCIAL | Identificación textual | Normalizar espacios y caracteres; restringir exposición |
| RUC | Identificador del proveedor | Validar 11 dígitos y usar para agrupación, no como predictor |
| RESOLUCION | Identificador documental | Conservar para trazabilidad |
| PERIODO / CONDICIONADO | Estado del registro | Normalizar categorías |
| FEC_INI / FEC_FIN | Fechas | Convertir a fecha; preservar faltantes |
| DURACION | Variable numérica | Convertir solo cuando la unidad y el dato sean interpretables |
| INFRACCION | Texto | Normalizar sin borrar el sentido jurídico |
| MONTO_MULTA | Numérica monetaria | Convertir a número; los faltantes permanecen como faltantes |
| DEPARTAMENTO / PROVINCIA / DISTRITO | Categóricas | Normalizar etiquetas |
| UBIGEO | Código territorial | Conservar como identificador categórico |
| INFRACCIONES_ASOCIADAS | Texto compuesto | Separar o analizar con reglas reproducibles |
| CANTIDAD_INFRACCIONES | Numérica derivada | Verificar contra las descripciones asociadas |

### 4.4. Estrategia de limpieza

Se aplicaron o definieron las siguientes reglas:

- Se identificó la fila completamente vacía para excluirla de los análisis, dejando constancia de su existencia.
- Se distinguieron registros principales y continuaciones para no perder infracciones asociadas a una misma resolución.
- Se validó la estructura del RUC y se generaron campos auxiliares de control.
- Se normalizaron fechas y campos numéricos sin reemplazar indiscriminadamente valores inválidos.
- Se identificaron seis combinaciones RUC–resolución repetidas. No se eliminaron automáticamente: primero debe comprobarse si son duplicados reales o registros con significado distinto.
- Los montos de multa ausentes no se reemplazaron por cero. La ausencia de información no equivale a una multa de cero soles.
- Las 14 descripciones faltantes se conservan como faltantes y deben tratarse como casos sin texto suficiente.
- Se mantuvieron los identificadores documentales para permitir auditoría y trazabilidad.

### 4.5. Datos dispersos y valores faltantes

La variable MONTO_MULTA presenta una proporción elevada de faltantes: 92.85% en los registros principales. Por tanto, no es apropiado imputar la mayoría de esos valores con cero ni asumir que la ausencia es aleatoria. La variable debe excluirse de un modelo principal de texto si su cobertura es insuficiente, o incorporarse en un análisis separado con indicador explícito de dato disponible y evaluación de sesgo.

Las fechas de fin y la duración también pueden estar ausentes o no ser interpretables. Se recomienda conservar indicadores de ausencia y no completar fechas sin respaldo documental. Para las 14 infracciones sin descripción se debe asignar un estado de revisión o “sin información suficiente”, no inventar una categoría.

### 4.6. Matriz de correlación

La matriz de correlación debe calcularse únicamente sobre variables numéricas válidas y con suficiente observación. No corresponde aplicar correlación de Pearson directamente a RUC, resolución, UBIGEO o categorías textuales codificadas arbitrariamente.

Para el análisis numérico se recomienda:

- Pearson para relaciones lineales entre variables continuas con distribución razonable.
- Spearman para relaciones monotónicas y variables numéricas con asimetría o valores extremos.
- Reportar junto a cada correlación el número de observaciones utilizadas, debido a los faltantes.
- No interpretar una correlación como causalidad.

**Resultado pendiente de incorporar:** no se dispone en los artefactos consultados de una matriz numérica reproducible con coeficientes y tamaño muestral por par. Por integridad, no se inventan coeficientes. La matriz final debe generarse sobre el CSV procesado y adjuntarse como figura o tabla en una revisión posterior.

### 4.7. Escalado diferencial por algoritmo

| Algoritmo | Escalado recomendado | Justificación |
|---|---|---|
| Árbol de Decisión | No requiere escalado | Las particiones se basan en umbrales y orden de variables |
| Random Forest | No requiere escalado | Los árboles mantienen su lógica ante cambios lineales de escala |
| SVM | Escalado de variables numéricas; TF-IDF normalizado | SVM es sensible a la magnitud de las variables y a la geometría del espacio |

Para texto, se propone TF-IDF. El vectorizador debe ajustarse exclusivamente con el conjunto de entrenamiento y luego transformar el conjunto de prueba. Este control evita fuga de información.

### 4.8. Etiquetado de infracciones

La clasificación automática inicial produjo propuestas para 4,108 descripciones. Entre las categorías de mayor frecuencia registradas se encuentran:

| Categoría propuesta | Registros | Proporción aproximada |
|---|---:|---:|
| Documentación falsa o adulterada | 1,604 | 39.05% |
| Información inexacta | 1,185 | 28.85% |
| Resolución contractual | 346 | 8.42% |
| Categoría mixta | 307 | 7.47% |
| No perfeccionar oferta | 296 | 7.21% |
| Contratación estando impedido | 276 | 6.72% |
| Otras / revisión | 50 | 1.22% |
| Incumplimiento de obligaciones | 39 | 0.95% |
| RNP | 5 | 0.12% |

Las frecuencias anteriores describen **etiquetas propuestas automáticamente**, no una verdad de terreno validada. Se identificaron 400 casos pendientes de revisión humana en el flujo de trabajo. Antes de entrenar modelos supervisados finales, las categorías deben ser verificadas por una persona competente y registrarse el estado de validación, revisor y observaciones.

---

## 5. Fase 2: Cuadro comparativo de rendimiento sistémico

### 5.1. Diseño experimental

Se seleccionaron los siguientes algoritmos:

1. Árbol de Decisión (Decision Tree).
2. Random Forest.
3. Support Vector Machine (SVM).

La estrategia definida para la evaluación es:

- Separación entrenamiento/prueba de 80/20.
- Agrupación por RUC mediante una estrategia como GroupShuffleSplit, para evitar que antecedentes del mismo proveedor aparezcan simultáneamente en entrenamiento y prueba.
- Semilla aleatoria 42 para reproducibilidad.
- Ajuste del TF-IDF exclusivamente con los datos de entrenamiento.
- Evaluación con Accuracy, precisión, recall, F1-score, matriz de confusión y métricas por clase.
- Registro del tiempo real de entrenamiento e inferencia en el mismo entorno de ejecución.

La tarea de clasificación se limita al tipo de infracción dentro del corpus disponible. No es una clasificación de proveedores sancionados frente a no sancionados.

### 5.2. Métricas y fórmulas

- **Accuracy:** proporción de predicciones correctas sobre el total.
- **Precisión:** proporción de predicciones positivas correctas entre todas las predicciones positivas de una clase.
- **Recall:** proporción de casos de una clase identificados correctamente.
- **F1-score:** media armónica de precisión y recall.
- **F1-macro:** promedio del F1 por clase, dando el mismo peso a cada categoría.
- **Tiempo de entrenamiento:** segundos transcurridos durante el ajuste del pipeline.
- **Tiempo de inferencia:** segundos necesarios para predecir un conjunto de tamaño documentado.

En un conjunto con clases desbalanceadas, el F1-macro y el reporte por clase son esenciales; Accuracy por sí sola puede ocultar un rendimiento deficiente en categorías minoritarias.

### 5.3. Tabla comparativa

| Criterio | Árbol de Decisión | Random Forest | SVM |
|---|---|---|---|
| Accuracy | Pendiente de medición | Pendiente de medición | Pendiente de medición |
| Precisión (macro) | Pendiente | Pendiente | Pendiente |
| Recall (macro) | Pendiente | Pendiente | Pendiente |
| F1-score (macro) | Pendiente | Pendiente | Pendiente |
| Tiempo de entrenamiento (s) | Pendiente | Pendiente | Pendiente |
| Tiempo de inferencia (s) | Pendiente | Pendiente | Pendiente |
| Explicabilidad | Alta | Media | Baja–media |
| Sensibilidad al escalado | Baja | Baja | Alta |
| Consideración operativa | Modelo sencillo y auditable | Mayor coste; combina árboles | Puede funcionar bien en texto disperso; requiere ajuste |

**Interpretación:** la tabla presenta la comparación metodológica y cualitativa, no resultados experimentales. Las métricas y tiempos se dejan pendientes porque no se ha confirmado un entrenamiento final con etiquetas humanas validadas. No sería válido completar esas celdas con estimaciones o valores simulados y presentarlos como resultados reales.

### 5.4. Criterio para seleccionar el modelo ganador

La selección final debe ponderar:

- F1-macro y recall por clase, en especial para categorías minoritarias.
- Estabilidad de resultados entre ejecuciones.
- Tiempo y memoria requeridos para entrenar e inferir.
- Capacidad de explicar una predicción y rastrear las variables o términos relevantes.
- Robustez ante texto incompleto, errores de captura y cambios de distribución.
- Facilidad de mantener y actualizar el modelo.

No se declara un ganador empírico hasta disponer de la tabla de métricas validada. Como hipótesis de trabajo, SVM es un candidato competitivo para texto vectorizado con TF-IDF; Random Forest puede capturar relaciones no lineales y Árbol de Decisión ofrece mayor facilidad de explicación. La evidencia experimental debe decidir.

---

## 6. Fase 3: Análisis de perturbación y robustez

### 6.1. Objetivo

Evaluar qué ocurre cuando los datos recibidos en producción difieren de los usados durante el entrenamiento. El escenario de la rúbrica considera una degradación del 30% de la variable principal. En este caso, la variable principal de clasificación es la descripción textual de la infracción.

### 6.2. Escenarios de fallo propuestos

| Escenario | Perturbación | Riesgo que se evalúa |
|---|---|---|
| A | Eliminar aleatoriamente el 30% de los textos o dejarlos vacíos | Pérdida de información de entrada |
| B | Sustituir el 30% de los textos por descripciones truncadas | Menor contexto semántico |
| C | Introducir errores ortográficos y variaciones de formato en el 30% | Sensibilidad a ruido de captura |
| D | Ingresar categorías o términos no vistos durante el entrenamiento | Cambio de distribución |
| E | Eliminar campos auxiliares numéricos en el 30% de los registros | Dependencia de variables complementarias |

La perturbación debe aplicarse a una copia de prueba, nunca a los datos originales. Se deben conservar la semilla, el porcentaje, el tipo de perturbación y la cantidad de registros afectados.

### 6.3. Comparación conceptual ante una degradación del 30%

- **SVM:** si la clasificación depende principalmente de TF-IDF sobre la descripción, la eliminación o alteración del texto puede cambiar de forma importante el vector de entrada y la posición del ejemplo respecto al hiperplano. Es un candidato a degradarse con rapidez cuando el texto pierde términos informativos. La magnitud real debe medirse.
- **Árbol de Decisión:** puede ser sensible si las ramas dependen de términos o variables afectadas. Su estructura es fácil de inspeccionar, pero una ruta de decisión puede cambiar ante valores ausentes o entradas no previstas.
- **Random Forest:** el promedio de múltiples árboles puede reducir la varianza y amortiguar algunos cambios puntuales. Sin embargo, no es inmune a una pérdida sistemática de la variable principal: si muchos árboles dependen de la misma información degradada, también caerá su rendimiento.

**Respuesta conceptual a la rúbrica:** bajo una degradación concentrada en el texto, SVM puede ser el primero en mostrar una caída importante si sus vectores TF-IDF pierden términos discriminativos. Random Forest podría mantener mayor estabilidad relativa si dispone de señales complementarias independientes y suficientemente informativas. Esta es una hipótesis razonada, no un resultado medido ni una garantía: si los tres modelos dependen del mismo texto, todos pueden degradarse sustancialmente.

### 6.4. Protocolo para medir robustez

1. Entrenar los modelos con la partición original y etiquetas validadas.
2. Medir métricas sobre la prueba sin perturbación.
3. Crear copias de la prueba con 30% de perturbación, usando semillas registradas.
4. Aplicar exactamente las mismas filas perturbadas a los tres modelos.
5. Comparar el cambio absoluto y relativo en F1-macro, recall por clase y tasa de predicciones inválidas.
6. Repetir con varias semillas y reportar promedio y dispersión.
7. Documentar las clases que pierden mayor recall y los casos que requieren revisión humana.

**Estado:** el análisis conceptual está desarrollado. No se afirma que el experimento cuantitativo de perturbación haya sido ejecutado ni se presentan porcentajes de caída inventados.

### 6.5. Controles de robustez en producción

- Validar que la descripción no esté vacía y registrar su longitud.
- Detectar entradas fuera de distribución y categorías desconocidas.
- No convertir automáticamente una entrada inválida en una predicción confiable.
- Mostrar una advertencia y derivar a revisión humana cuando la calidad del texto sea insuficiente.
- Monitorear cambios en frecuencia de categorías, términos y valores faltantes.
- Versionar el modelo y el vectorizador conjuntamente.
- Conservar trazas de versión, fecha, entrada procesada y resultado, respetando las reglas de privacidad.

---

## 7. Fase 4: Conclusiones y decisiones de arquitectura

### 7.1. Decisiones de arquitectura

La arquitectura React + FastAPI + PostgreSQL permite separar la experiencia de usuario, la lógica de negocio y la persistencia. GitHub proporciona control de versiones y automatización de pruebas; Vercel y Render permiten desplegar frontend y backend por separado; Supabase proporciona PostgreSQL administrado.

La elección prioriza herramientas de bajo coste y despliegue sencillo. Los planes gratuitos pueden tener límites de almacenamiento, recursos, tiempo de inactividad o disponibilidad; por ello, deben revisarse antes de un uso institucional. El coste cero no debe confundirse con disponibilidad garantizada para producción crítica.

### 7.2. Consideraciones éticas, legales y de privacidad

- El sistema es una herramienta de apoyo y no sustituye la evaluación jurídica ni la decisión administrativa.
- Un antecedente histórico no demuestra por sí solo un incumplimiento futuro.
- Las propuestas automáticas deben identificarse como tales hasta ser validadas.
- Debe existir trazabilidad de la fuente, resolución, fecha de consulta y versión del modelo.
- Los datos personales y empresariales deben tratarse con controles de acceso, minimización y protección.
- El dataset con RUC y razones sociales no debe publicarse en un repositorio público.
- Los reportes deben indicar fecha de corte y limitaciones de cobertura.
- Las decisiones que afecten a proveedores deben permitir revisión humana y corrección de datos.

### 7.3. Modelo ganador: decisión condicionada

No se declara un modelo ganador definitivo sin métricas experimentales calculadas sobre etiquetas verificadas. La recomendación de arquitectura es mantener los tres algoritmos en el pipeline de evaluación y seleccionar el modelo solo después de revisar F1-macro, recall por clase, tiempos y robustez.

Si SVM obtiene el mejor rendimiento en texto y mantiene estabilidad aceptable, puede seleccionarse para clasificación textual, siempre que se acompañe de controles de calidad de entrada y mecanismos de explicación adecuados. Si Random Forest ofrece un rendimiento comparable con mayor estabilidad y mejores señales complementarias, puede ser preferible para el despliegue. Si la prioridad principal es la auditabilidad, el Árbol de Decisión puede servir como referencia explicable, aunque su desempeño debe comprobarse.

### 7.4. Viabilidad operativa

La aplicación puede desplegarse con una arquitectura modular y servicios administrados. Para el piloto se recomienda:

- Limitar el acceso mediante autenticación y roles.
- Mantener secretos fuera del repositorio.
- Ejecutar migraciones de base de datos durante el despliegue.
- Registrar auditoría de operaciones sensibles.
- Configurar CORS con dominios explícitos.
- Mantener respaldos y un procedimiento de recuperación.
- No habilitar decisiones automáticas adversas basadas exclusivamente en el indicador histórico.

### 7.5. Limitaciones

1. El corpus está compuesto por antecedentes sancionatorios y no representa todo el universo de proveedores.
2. Las etiquetas automáticas todavía requieren validación humana.
3. La alta proporción de multas faltantes impide tratarlas como variable completa.
4. Las descripciones pueden contener lenguaje jurídico histórico y cambios normativos.
5. Las métricas de clasificación no prueban capacidad de predecir incumplimientos futuros.
6. La robustez cuantitativa y los tiempos reales deben medirse en el entorno de ejecución documentado.

---

## 8. Conclusiones

1. El diagnóstico permitió identificar dimensiones, campos, registros principales y de continuación, faltantes y posibles duplicidades del dataset GORELL.
2. La limpieza debe preservar la trazabilidad y evitar imputaciones sin sustento, especialmente convertir multas faltantes en cero o eliminar registros repetidos sin revisión.
3. La clasificación automática de infracciones es una etapa de propuesta de etiquetas; la validación humana es requisito previo para entrenar y reportar modelos supervisados finales.
4. Árbol de Decisión, Random Forest y SVM presentan compromisos distintos entre explicabilidad, capacidad de modelado, escalado y coste computacional. No existe evidencia suficiente para declarar un ganador empírico sin métricas calculadas.
5. Una degradación del 30% de la descripción textual puede afectar a los tres modelos. SVM puede ser sensible a la pérdida de términos; Random Forest podría amortiguar perturbaciones si cuenta con señales complementarias, pero esto debe comprobarse mediante pruebas controladas.
6. La arquitectura propuesta es modular y de coste inicial reducido, pero el uso productivo requiere controles de seguridad, privacidad, disponibilidad y supervisión humana.
7. PROVEEDOR RISK AI debe presentarse como un sistema de consulta y apoyo basado en antecedentes históricos, no como un predictor de conducta futura ni como un mecanismo autónomo de sanción o exclusión.

## 9. Bibliografía y fuentes de referencia

- Tribunal de Contrataciones del Estado (TCE) / Organismo Supervisor de las Contrataciones del Estado (OSCE). Registros de resoluciones y sanciones utilizados en el conjunto de datos del caso GORELL. Fecha de corte documentada: 29 de mayo de 2024.
- Plataforma Nacional de Datos Abiertos del Perú. Portal de datos abiertos: https://www.datosabiertos.gob.pe/
- scikit-learn. *User Guide: Supervised learning, feature extraction and model evaluation*. https://scikit-learn.org/stable/user_guide.html
- scikit-learn. *TfidfVectorizer*. https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html
- scikit-learn. *GroupShuffleSplit*. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupShuffleSplit.html
- scikit-learn. *Classification metrics*. https://scikit-learn.org/stable/modules/model_evaluation.html
- FastAPI. *Official Documentation*. https://fastapi.tiangolo.com/
- PostgreSQL. *Official Documentation*. https://www.postgresql.org/docs/
- React. *Official Documentation*. https://react.dev/
- OWASP Foundation. *Application Security Verification Standard*. https://owasp.org/www-project-application-security-verification-standard/

---

## 10. Anexo: pendientes para cerrar la evaluación experimental

| Pendiente | Evidencia que debe incorporarse |
|---|---|
| Validación de etiquetas | Archivo de categorías revisadas, estado VALIDADA, revisor y observación |
| Matriz de correlación | Figura/tabla generada desde variables numéricas válidas, con n por par |
| Entrenamiento supervisado | Registro de ejecución y versiones de datos/modelos |
| Métricas de los tres algoritmos | Accuracy, precisión, recall, F1-macro, reporte por clase y matriz de confusión |
| Complejidad temporal | Segundos de entrenamiento e inferencia, hardware y tamaño evaluado |
| Robustez al 30% | Resultados de prueba base y perturbada, semillas y variación de métricas |
| Modelo ganador | Decisión sustentada en resultados, coste, explicabilidad y riesgos |
| Evidencia de despliegue | Capturas o enlaces de frontend, API, base de datos y CI aprobada |

**Criterio de presentación:** las celdas pendientes no deben sustituirse por valores supuestos. Si no se completa la validación o la ejecución, se debe declarar explícitamente como limitación del trabajo.
