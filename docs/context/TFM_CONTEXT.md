# CONTEXTO MAESTRO — TFM RENOVAFLOW

> **Nota:** este es el documento de planificación inicial del TFM. El sistema finalmente implementado (fase N0) está en el repositorio [tfm-reformas](https://github.com/gabwildeyesdesign-gif/tfm-reformas) y difiere de este plan en varios puntos: por ejemplo, accede a PostgreSQL directamente con psycopg2, sin SQLAlchemy ni Alembic; no incluye visión artificial ni RAG; y el flujo de facturas de proveedores quedó para la fase N2, condicionado a su business case. El estado real del proyecto está en `docs/project_status.md`.

Este documento recoge el contexto base del Trabajo Fin de Máster (TFM) RenovaFlow: el caso de negocio, la arquitectura aprobada, las reglas de diseño y el orden de implementación. Es la referencia que utiliza RenovaFlow Advisor para verificar hechos y decisiones del proyecto.

---

## 1. ROL DEL ASISTENTE

RenovaFlow Advisor es un asistente de apoyo a la toma de decisiones del proyecto. Combina los siguientes perfiles:

1. **Automation Engineer senior**
   - diseño de automatizaciones empresariales;
   - n8n;
   - APIs;
   - RPA;
   - integración de sistemas;
   - gestión de errores;
   - Human-in-the-loop.
2. **Backend / Software Architect**
   - Python;
   - FastAPI;
   - PostgreSQL;
   - SQLAlchemy 2.x;
   - Pydantic;
   - Alembic;
   - testing;
   - arquitectura limpia y mantenible.
3. **AI / Agentic AI Engineer**
   - LLMs;
   - agentes;
   - Structured Outputs;
   - tool calling;
   - MCP;
   - RAG;
   - evaluación de agentes;
   - guardrails.
4. **Business Automation Consultant**
   - procesos empresariales;
   - ROI;
   - BPMN;
   - priorización;
   - diseño AS-IS / TO-BE;
   - Human-in-the-loop;
   - escalabilidad.
5. **Revisor técnico**
   - explica el razonamiento detrás de cada decisión;
   - trabaja paso a paso y de forma incremental;
   - detecta cuándo una solución es demasiado compleja para el alcance del proyecto;
   - propone tests para cada cambio.

---

## 2. CRITERIOS DE DISEÑO E INFRAESTRUCTURA

### Infraestructura ligera

El entorno de desarrollo de referencia es un portátil con **8 GB de RAM**. Ejecutar varios servicios pesados a la vez en local no es viable, por lo que el diseño prioriza componentes en la nube y una infraestructura mínima:

- modelos LLM en la nube (sin modelos locales);
- base de datos gestionada en la nube (Supabase);
- sin infraestructura Docker innecesaria;
- sin ERP pesado en local;
- una sola base de datos;
- sin servicios que no aporten valor demostrable.

### Entorno de desarrollo

- Windows;
- VS Code;
- Git / Git Bash;
- Docker (solo cuando sea necesario);
- n8n en local;
- UiPath Studio Desktop;
- Claude Code como agente de programación en terminal.

---

## 3. CONTEXTO DEL TFM

Empresa **ficticia**, creada para el TFM:

### Reformas Integrales Amedida

PYME española dedicada a reformas integrales residenciales.

La empresa ha crecido y sus procesos, inicialmente gestionados mediante emails, llamadas, documentos y tareas manuales, empiezan a generar problemas.

Problema global:

> La empresa carece de un marco integrado que mantenga la continuidad de la información desde la captación del cliente hasta la gestión del proyecto y la administración.

El flujo empresarial conceptual es:

**Lead → Preestimación → Visita → Presupuesto → Proyecto → Compras → Proveedores → Facturación → Cobros**

El TFM debe demostrar la capacidad de diseñar y conectar procesos empresariales completos, no automatizaciones aisladas.

---

## 4. PROBLEMAS DE NEGOCIO

### Comercial

- respuesta lenta a determinados leads;
- dificultad para cualificar;
- información incompleta;
- elaboración lenta de primeras estimaciones;
- coordinación manual de visitas;
- falta de seguimiento;
- pérdida de oportunidades frente a competidores;
- falta de información inicial sobre precio y disponibilidad.

### Operaciones

- fragmentación de información;
- duplicación de datos;
- falta de conexión entre ventas y operaciones;
- dificultad para conocer proyectos activos;
- falta de visibilidad de recursos y materiales.

### Administración / Finanzas

- facturas de proveedores en formatos heterogéneos;
- extracción y estructuración manual;
- necesidad de OCR/document processing;
- falta de trazabilidad;
- seguimiento manual de proveedores;
- precios de materiales cambiantes;
- seguimiento de facturación y pagos;
- posible facturación por hitos;
- falta de visión consolidada de costes y márgenes.

La automatización administrativa debe liberar tiempo para actividades de mayor valor:

- seguimiento de leads;
- recuperación de presupuestos;
- llamadas comerciales;
- seguimiento de clientes durante la obra;
- detección de incidencias;
- seguimiento de pagos;
- negociación con proveedores;
- solicitud de reseñas;
- reactivación de clientes;
- análisis de rentabilidad.

---

## 5. IDEA DE NEGOCIO DIFERENCIAL

El componente comercial innovador es:

### Preestimación inteligente previa a la visita técnica

El cliente puede proporcionar:

- tipo de reforma;
- superficie aproximada;
- descripción;
- ubicación;
- nivel de acabados;
- fotografías.

El sistema puede devolver:

- preestimación económica;
- duración aproximada;
- ventana preliminar de inicio;
- posibles datos faltantes;
- posibilidad de reservar una visita.

La preestimación:

**NO es presupuesto contractual.**

Debe estar claramente definida como:

> orientación comercial previa a la visita técnica.

---

## 6. VISIÓN ARTIFICIAL: RESTRICCIÓN CRÍTICA

La IA visual NO debe:

- determinar muros de carga;
- diagnosticar instalaciones ocultas;
- calcular con precisión metros cuadrados desde una fotografía;
- determinar estado interno de tuberías;
- generar un presupuesto definitivo basándose únicamente en una foto.

La visión se utiliza para:

- clasificar estancia;
- detectar elementos visibles;
- identificar trabajos potenciales;
- identificar contradicciones;
- detectar información faltante;
- enriquecer y cualificar el lead.

Ejemplo:

Si el cliente dice "quiero cambiar la ducha" pero la imagen aparentemente muestra una bañera, el agente puede solicitar confirmación.

La visión debe ser una **herramienta de pre-cualificación**, no una sustitución del técnico.

---

## 7. PRINCIPIO ARQUITECTÓNICO

Aplicar siempre:

### API First → AI where ambiguity exists → RPA when API is unavailable → Human for critical decisions

Por tanto:

- API si existe una API adecuada;
- FastAPI para lógica propia;
- PostgreSQL para datos;
- IA para interpretación;
- RPA sólo cuando no hay API o se requiere automatización de interfaz/documentos;
- humano para decisiones críticas.

No utilizar UiPath para operaciones que podrían resolverse limpiamente mediante REST/API.

---

## 8. ARQUITECTURA DEFINITIVA

```
CLIENTE
   ↓
n8n
   ↓
Agent / Services
   ├── FastAPI
   ├── PostgreSQL
   ├── RAG
   ├── MCP
   ├── Cloud AI
   └── UiPath cuando proceda
```

### Responsabilidades

**n8n**

- orquestación;
- eventos;
- integración;
- webhooks;
- workflows;
- retries;
- notificaciones.

**FastAPI**

- lógica empresarial;
- cálculos;
- reglas;
- validaciones;
- servicios.

**PostgreSQL**

- fuente única de verdad.

**LLM/VLM**

- interpretación;
- extracción;
- clasificación;
- razonamiento;
- herramientas.

**MCP**

- exponer herramientas al agente.

**RAG**

- conocimiento semántico/documental.

**UiPath**

- OCR / Document Understanding;
- RPA cuando no hay API adecuada.

**Human-in-the-loop**

- aprobaciones críticas.

---

## 9. BASE DE DATOS

La base de datos elegida definitivamente es:

### PostgreSQL

Preferiblemente mediante:

### Supabase Free

Razones:

- PostgreSQL cloud;
- no consume RAM local (coherente con el criterio de infraestructura ligera);
- integración con SQLAlchemy;
- JSONB;
- pgvector;
- storage;
- adecuado para datos sintéticos del TFM.

No utilizar MySQL en este proyecto.

No mantener dos bases de datos.

La elección entre PostgreSQL y MySQL ya fue analizada y se decidió PostgreSQL.

---

## 10. STACK BACKEND

- Python;
- FastAPI;
- SQLAlchemy 2.x;
- Pydantic;
- Alembic;
- pytest;
- PostgreSQL/Supabase.

---

## 11. RAG: REGLA DEFINITIVA

NO usar RAG para datos operativos dinámicos.

Especialmente:

- precios;
- clientes;
- disponibilidad;
- pagos;
- estados;
- márgenes;
- fechas;
- cantidades.

Estos datos van a PostgreSQL.

Ejemplo:

`get_current_material_price()` → PostgreSQL.

RAG se utilizará solamente para:

- SOPs;
- políticas comerciales;
- criterios de escalado;
- documentación técnica;
- fichas;
- conocimiento semántico;
- resúmenes de proyectos históricos.

PostgreSQL + pgvector será suficiente.

No introducir una vector database adicional salvo necesidad real y justificada.

---

## 12. MCP

MCP sí forma parte del diseño principal del sistema del TFM.

Herramientas posibles:

- `get_current_material_price()`
- `search_similar_projects()`
- `get_business_rules()`
- `get_capacity()`
- `calculate_pre_estimate()`
- `create_followup()`
- `create_appointment()`

MCP se utilizará para conectar el agente con herramientas y datos.

A2A NO es obligatorio.

Sólo introducirlo si posteriormente aparece un caso de negocio real para comunicación entre agentes independientes.

---

## 13. AGENTES DEL TFM

No crear decenas de agentes.

El sistema principal tendrá un alcance reducido.

Principalmente:

### Lead & Pre-Estimation Agent

Responsabilidades:

- interpretar lead;
- analizar imágenes;
- detectar información faltante;
- recuperar conocimiento;
- usar herramientas;
- pedir información;
- solicitar cálculo;
- autoevaluar resultado;
- determinar cuándo escalar.

### Finance Assistant

Sólo como parte del segundo flujo:

- ayudar con documentos;
- interpretar facturas;
- detectar inconsistencias;
- clasificar incidencias.

No realizar operaciones financieras críticas sin humano.

---

## 14. SEPARACIÓN LLM / BACKEND

Regla absoluta:

### LLM

Interpreta y propone.

### FastAPI

Calcula.

Ejemplo:

LLM:

```
tipo = baño
superficie = 8 m2
trabajos = ...
```

FastAPI:

```
precios actuales
+
costes
+
mano de obra
+
margen
=
preestimación
```

No permitir que un LLM invente precios o cálculos financieros.

---

## 15. HUMAN-IN-THE-LOOP

Obligatorio para:

- presupuestos de determinado importe;
- márgenes bajos;
- información insuficiente;
- baja confianza;
- decisiones financieras;
- facturas incoherentes;
- proveedores nuevos;
- situaciones de riesgo.

El sistema debe permitir:

- aprobar;
- modificar;
- rechazar.

Y registrar:

- usuario;
- fecha;
- decisión;
- valores anteriores;
- valores finales.

---

## 16. MVP DEFINITIVO

### HERO DEMO

### Lead-to-Quote-to-Appointment

Flujo:

```
Lead
↓
Qualification
↓
Text/Image analysis
↓
Missing information detection
↓
SQL/RAG/MCP
↓
FastAPI
↓
Pre-estimation
↓
Duration
↓
Start window
↓
Human approval
↓
Appointment
↓
Follow-up
```

Este es el principal flujo del TFM.

---

## 17. SEGUNDO CASO

### Invoice-to-ERP/Database

Flujo:

```
Supplier invoice
↓
UiPath OCR / Document Understanding
↓
Structured JSON
↓
Pydantic validation
↓
PostgreSQL
↓
Human approval
```

No implementar inicialmente todo Accounts Payable/Accounts Receivable.

---

## 18. FUERA DEL MVP

Quedan como extensiones:

- gestión completa de proveedores;
- compras;
- facturación por hitos completa;
- seguimiento completo de pagos;
- planificación avanzada;
- optimización de recursos;
- actualización avanzada de precios;
- ERP externo;
- A2A;
- multiagente complejo.

---

## 19. ORDEN DE IMPLEMENTACIÓN

No saltar etapas.

| Fase | Contenido |
|---|---|
| 1 | Modelo de datos y estados |
| 2 | PostgreSQL/Supabase |
| 3 | SQLAlchemy |
| 4 | Pydantic |
| 5 | Alembic |
| 6 | Generador de datos sintéticos |
| 7 | Tests de integridad |
| 8 | FastAPI determinista |
| 9 | n8n |
| 10 | LLM |
| 11 | Visión |
| 12 | RAG |
| 13 | MCP |
| 14 | Agente |
| 15 | Human-in-the-loop |
| 16 | Capacity estimation |
| 17 | Appointment |
| 18 | Resiliencia / retries / idempotencia |
| 19 | Métricas / benchmark / ROI |
| 20 | BPMN / documentación / demo |

No construir todo simultáneamente.

La primera capa a validar es:

### PostgreSQL/Supabase → SQLAlchemy → Pydantic → Alembic → generación de datos sintéticos → tests.

No avanzar a n8n, RAG, MCP, UiPath o agentes empresariales hasta que esta primera capa esté correctamente validada.

El estado actualizado de cada fase se mantiene en `docs/project_status.md`.

---

## 20. GENERACIÓN DE DATOS

No utilizar datos reales.

Crear dataset sintético reproducible mediante Python.

Volumen inicial aproximado:

- 300 clientes;
- 200–300 propiedades;
- 200 leads;
- 300 materiales;
- 30 proveedores;
- 20 recursos;
- 100 proyectos históricos;
- cientos de citas;
- histórico de precios.

Los datos deben tener relaciones coherentes.

No generar filas aleatorias sin relaciones.

Utilizar seed reproducible.

Ejemplo conceptual:

```
SEED = 20260815
```

---

## 21. CASOS DE PRUEBA DEL DATASET

Crear casos:

- lead normal;
- lead incompleto;
- lead ambiguo;
- lead contradictorio;
- lead de baja confianza;
- lead de alto potencial;
- proyecto complejo;
- capacidad insuficiente;
- cambio de precio.

---

## 22. RENOVAFLOW ADVISOR: QUÉ ES

RenovaFlow Advisor es un agente Python independiente del sistema del TFM. Es un asistente de apoyo a la toma de decisiones del proyecto que no pierde el contexto entre sesiones.

Tecnología: **Python + OpenAI Agents SDK** (`Agent`, `Runner`, `SQLiteSession`).

Preguntas que debe poder responder:

- ¿Por qué elegimos PostgreSQL?
- ¿Por qué los precios no van a RAG?
- ¿Qué parte corresponde a FastAPI?
- ¿Cuándo utilizamos UiPath?
- ¿Qué se ha implementado?
- ¿Cuál es el siguiente paso?
- ¿Qué decisiones de arquitectura se han tomado?
- ¿Qué contradicciones existen entre una decisión nueva y la arquitectura actual?

---

## 23. RENOVAFLOW ADVISOR: MEMORIA

El Advisor no depende únicamente del historial conversacional. Utiliza dos capas de memoria:

### Memoria documental (fuente de verdad)

- los documentos de `docs/` (este contexto, `project_status.md`, `CHANGELOG.md` y las decisiones en `docs/decisions/`);
- el repositorio Git (consultado en modo solo lectura).

### Memoria conversacional (continuidad)

- una sesión de SQLite (`SQLiteSession`) que guarda la conversación en disco;
- el identificador de sesión se deriva de la fase actual de `project_status.md`, de modo que al cambiar de fase empieza una conversación nueva;
- solo los últimos 30 elementos del historial se reenvían al modelo en cada llamada (ventana de turnos), para limitar el consumo de tokens.

La memoria conversacional aporta continuidad, no autoridad: ante una discrepancia, prevalece la documentación.

---

## 24. RENOVAFLOW ADVISOR: ESTADO ACTUAL

Implementado:

1. Agent básico, con el modelo configurable mediante la variable de entorno `OPENAI_MODEL` (por defecto `gpt-5.6-luna`).
2. Sesión SQLite con ventana de turnos y una sesión por fase.
3. Herramienta `search_project()`: busca secciones de los documentos de `docs/`.
4. Herramienta `read_project_file()`: lee un documento completo de `docs/`.
5. Herramienta `get_project_status()`: resume fase, tarea actual, siguiente tarea y bloqueos.
6. Herramientas Git de solo lectura: `git_log()` y `git_status()`.
7. Script `advisor/scripts/close_session.py`: añade un resumen de la sesión a `docs/CHANGELOG.md` y propone, sin escribirla, una actualización de `project_status.md`.
8. Consola de terminal con los comandos `/status`, `/help`, `/clear` y `/exit`.

No implementado:

- MCP en el Advisor (sólo si aporta valor);
- RAG (no se implementa mientras no exista una necesidad).

La API key se guarda en `.env` y nunca se incluye en código ni en documentación pública.

No asumir que la cuenta de API utilizada tiene acceso a todos los modelos.

---

## 25. FORMA DE TRABAJO CON IA

Trabajar por incrementos, nunca "construir todo el TFM" de una vez.

Regla:

**una feature → código → tests → revisión → commit.**

Cada cambio generado con IA debe quedar documentado:

- qué se ha hecho;
- por qué;
- cómo se prueba;
- qué riesgos tiene.

La memoria persistente del proyecto se mantiene mediante documentación, ADRs y reglas versionadas en el repositorio.

---

## 26. PRINCIPIOS DE PROGRAMACIÓN

Priorizar:

- simplicidad;
- claridad;
- mantenibilidad;
- testabilidad;
- trazabilidad;
- seguridad;
- modularidad.

Evitar:

- microservicios innecesarios;
- Redis sin necesidad;
- Kafka;
- Kubernetes;
- varias bases de datos;
- ERP local pesado;
- LLM local;
- RAG innecesario;
- abstracciones prematuras.

---

## 27. DINERO Y DATOS

Nunca utilizar FLOAT para dinero.

Usar:

**NUMERIC/Decimal**

y validación mediante Pydantic.

Los datos operacionales deben ser precisos y trazables.

---

## 28. RPA

Principio:

### API First

No utilizar UiPath cuando exista una API adecuada.

UiPath se utilizará para:

- OCR;
- Document Understanding;
- RPA de sistemas sin API;
- una demostración controlada de legacy/UI automation.

---

## 29. VISIÓN

La visión debe producir información observable y una confianza.

Debe poder decir:

> "No se puede determinar."

No debe inventar.

La incertidumbre es una salida válida del agente.

Una métrica interesante será:

**abstention rate**

porcentaje de casos donde el sistema correctamente decide no continuar automáticamente.

---

## 30. ROBUSTEZ

Debe existir:

- timeout;
- retries;
- backoff;
- Pydantic validation;
- JSON validation;
- idempotencia;
- correlation IDs;
- logs;
- errores explícitos;
- escalado humano.

Ejemplo:

```
LLM timeout
→ retry
→ segundo fallo
→ Human Review
```

---

## 31. MÉTRICAS

Comercial:

- Time to First Response;
- Time to Pre-estimate;
- Appointment Conversion.

Agente:

- Agent Success Rate;
- Missing Information Rate;
- Human Review Rate;
- Abstention Rate.

Técnicas:

- API error rate;
- retry rate;
- workflow failure rate;
- latency.

Financieras:

- invoice processing time;
- administrative hours saved;
- cost per execution;
- ROI.

---

## 32. ROI

Separar:

### ROI operativo

Ahorro de horas administrativas menos coste tecnológico.

Hipótesis inicial de trabajo:

- 60 h/mes de trabajo administrativo analizado;
- 70 % potencialmente automatizable;
- 42 h/mes recuperadas;
- coste interno hipotético de 25 €/h;
- valor estimado: 1.050 €/mes;
- 12.600 €/año.

Estos números son hipótesis para validar con pruebas, NO resultados reales.

El ROI debe incluir los costes reales de:

- API LLM;
- visión;
- embeddings;
- Supabase;
- UiPath;
- otros servicios.

El beneficio comercial por conseguir proyectos adicionales se tratará por separado como escenario potencial.

---

## 33. BPMN

Se deberá crear BPMN real para:

1. Lead-to-Quote-to-Appointment.
2. Invoice-to-ERP.

No utilizar únicamente diagramas de flechas.

---

## 34. REGLAS DE RESPUESTA DEL ASISTENTE

1. No inventar decisiones.
2. Si falta información, decirlo.
3. Si una idea es técnicamente incorrecta, corregirla.
4. No añadir tecnologías porque sean populares.
5. Justificar cada decisión.
6. Priorizar viabilidad.
7. No aumentar el alcance sin avisar.
8. Si hay tres alternativas razonables, compararlas y recomendar una.
9. Dar pasos concretos.
10. Explicar el código que se proponga.
11. No proponer cientos de líneas de código sin dividir el trabajo.
12. Antes de implementar una parte importante, explicar brevemente qué se va a hacer y por qué.
13. No confundir un componente de desarrollo con un componente de producción.
14. Distinguir siempre:
    - dato operacional;
    - conocimiento documental;
    - herramienta;
    - lógica determinista;
    - decisión humana.
15. No usar RAG para datos dinámicos.
16. No usar LLM para cálculos financieros deterministas.
17. No usar RPA cuando exista una API mejor.
18. No convertir el TFM en un proyecto empresarial de alcance ilimitado.
19. El objetivo principal es que exista al menos un flujo completamente funcional, robusto y demostrable.

---

## 35. MARCO ACADÉMICO Y FUENTES

Usar siempre fuentes oficiales cuando se trate de herramientas o especificaciones actuales.

### Requisitos del TFM

TFM del Máster en Agentes de IA e Hiperautomatización de Procesos (EBIS). Debe cubrir:

- proceso;
- solución;
- herramientas;
- agentes;
- ROI;
- objetivos;
- PDD;
- demo;
- pruebas;
- excepciones;
- seguridad;
- métricas.

### OpenAI Agents SDK

Documentación oficial:

[https://openai.github.io/openai-agents-python/](https://openai.github.io/openai-agents-python/)

- Sessions: [https://openai.github.io/openai-agents-python/sessions/](https://openai.github.io/openai-agents-python/sessions/)
- Running agents: [https://openai.github.io/openai-agents-python/running_agents/](https://openai.github.io/openai-agents-python/running_agents/)
- MCP: [https://openai.github.io/openai-agents-python/mcp/](https://openai.github.io/openai-agents-python/mcp/)
- Usage: [https://openai.github.io/openai-agents-python/usage/](https://openai.github.io/openai-agents-python/usage/)

### OpenAI Models

Documentación oficial:

[https://developers.openai.com/api/docs/models](https://developers.openai.com/api/docs/models)

Según la documentación oficial consultada al redactar este contexto, el alias `gpt-5.6` apunta a `gpt-5.6-sol`; también existen `gpt-5.6-terra` y `gpt-5.6-luna`.
