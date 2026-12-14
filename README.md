
# AI Project Estimator — LIDR AI Engineering

## Descripción

Aplicación de inteligencia artificial desarrollada con Python,
FastAPI, Streamlit, Pydantic, Jinja2 y Anthropic Claude para
generar estimaciones preliminares de proyectos de software.

La aplicación combina generación mediante inteligencia artificial
con validaciones y cálculos deterministas, separando la estimación
del esfuerzo de las operaciones matemáticas y de la presentación
de los resultados.

Este proyecto es un ejercicio académico. Las estimaciones no
representan cotizaciones comerciales verificadas.

## Tecnologías

- Python 3.13
- FastAPI
- Uvicorn
- Streamlit
- Pydantic
- Pydantic Settings
- Jinja2
- HTTPX
- Anthropic Native SDK
- Claude Haiku 4.5
- Decimal — Python Standard Library
- Pytest
- GitHub Actions
- uv

## Funcionalidades

### Product UI

- Formulario estructurado de estimación.
- Selección del tipo de proyecto.
- Selección del nivel de detalle.
- Selección del formato de presentación.
- Standard y Structured Mode.
- Comunicación HTTP con FastAPI.
- Conservación de la última estimación exitosa.
- Cambio de presentación sin llamadas adicionales al LLM.
- Observabilidad y consumo acumulado durante la sesión.

### Typed Input

Pydantic valida la estructura de las solicitudes antes de
enviarlas al LLM.

Tipos de proyecto:

- mobile_app
- web_saas
- internal_tool
- data_pipeline

Niveles de detalle:

- summary
- medium
- detailed

Formatos de presentación:

- phases_table
- line_items
- narrative

La descripción debe contener entre 20 y 2000 caracteres.

Las solicitudes inválidas reciben HTTP 422.

### Prompt Engineering

Los prompts se encuentran separados de la lógica de programación
mediante plantillas Jinja2 versionadas.

- system.j2: instrucciones para Standard Mode.
- structured_system.j2: instrucciones para Structured Mode.
- user.j2: descripción del proyecto.
- examples.j2: ejemplos ficticios de referencia.
- loader.py: carga y renderizado de las plantillas.

El sistema utiliza Few-Shot Prompting y contexto estático
previamente preparado.

## Arquitectura

```mermaid
flowchart TD
    A[Streamlit Product UI] --> B[FastAPI]
    B --> C[Pydantic Input Validation]
    C --> D[Jinja2 Prompt Loader]
    D --> E[Anthropic LLM Service]
    E --> F[Claude]
    F --> G{Estimation Mode}
    G -->|Standard| H[Markdown Response]
    G -->|Structured| I[Pydantic Output Validation]
    I --> J[Calculation Engine]
    J --> K[Evaluation Engine]
    K --> L[Estimation Renderer]
    H --> M[HTTP Response]
    L --> M
    M --> N[Streamlit Results]
```

### Estructura del proyecto

```text
ai-project-estimator/
├── .github/
│   └── workflows/
│       └── tests.yml
├── app/
│   ├── main.py
│   ├── config.py
│   ├── prompts/
│   │   ├── loader.py
│   │   └── estimation/
│   │       └── v1/
│   │           ├── system.j2
│   │           ├── structured_system.j2
│   │           ├── user.j2
│   │           └── examples.j2
│   ├── routers/
│   │   └── estimations.py
│   ├── schemas/
│   │   ├── estimation_form.py
│   │   ├── form_project_plan.py
│   │   └── project_plan.py
│   └── services/
│       ├── llm_service.py
│       ├── pricing.py
│       ├── estimation_calculator.py
│       ├── evaluation.py
│       ├── form_estimation.py
│       └── form_estimation_renderer.py
├── tests/
│   ├── test_api.py
│   ├── test_estimation.py
│   ├── test_form_api.py
│   ├── test_form_estimation.py
│   ├── test_form_estimation_renderer.py
│   ├── test_prompts.py
│   └── test_structure.py
├── streamlit_app.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Instalación

Requisitos:

- Python 3.13.
- uv.
- Una clave API válida de Anthropic.

Instalar las dependencias:

```powershell
uv sync --locked
```

En Windows, si aparecen problemas relacionados con hardlinks:

```powershell
$env:UV_LINK_MODE = "copy"
uv sync --locked
```

### Variables de entorno

Crear un archivo .env a partir de .env.example.

```dotenv
ANTHROPIC_API_KEY=your_private_api_key
LLM_PROVIDER=anthropic
LLM_MODEL=claude-haiku-4-5-20251001
APP_ENV=development
LOG_LEVEL=DEBUG
```

Nunca publicar el archivo .env ni compartir claves API.

## Ejecutar la aplicación

El frontend y el backend deben ejecutarse simultáneamente
en terminales independientes.

### Terminal 1 — FastAPI

```powershell
uv run python -m uvicorn app.main:app --reload
```

- Swagger: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

### Terminal 2 — Streamlit

```powershell
uv run python -m streamlit run streamlit_app.py
```

Interfaz: http://localhost:8501

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Application health |
| POST | /estimate | Generate a project estimation |
| POST | /estimate/render | Render an existing project plan |

### Generate Estimation

Standard Mode:

POST /estimate?structured=false

Structured Mode:

POST /estimate?structured=true

Example request:

```json
{
  "description": "Develop a CRM for a company with 200 employees.",
  "project_type": "web_saas",
  "detail_level": "summary",
  "output_format": "phases_table"
}
```

La respuesta incluye:

- text
- prompt_version
- metrics
- plan
- evaluation

Los campos plan y evaluation están disponibles en Structured Mode.

## Modalidades de estimación

### Standard Mode

Claude genera una estimación en texto libre siguiendo las
instrucciones de Jinja2.

Este modo conserva el comportamiento solicitado en el ejercicio
académico de Prompt Templating.

Los cálculos generados por el modelo requieren revisión humana.

### Structured Mode

Modalidad predeterminada de la interfaz Streamlit.

Claude genera un plan utilizando Native Structured Output
del SDK de Anthropic.

El modelo es responsable de estimar:

- Fases del proyecto.
- Tareas individuales.
- Horas base por tarea.
- Duraciones preliminares.
- Equipo recomendado.
- Riesgos y supuestos.
- Información faltante.

Python es responsable de:

- Validación estructural.
- Cálculo de horas y costos.
- Aplicación de contingencia.
- Evaluación matemática.
- Generación de la presentación final.

## Deterministic Calculation Engine

El motor utiliza Python y Decimal para realizar operaciones
matemáticas independientemente del LLM.

Valores de referencia:

- Tarifa: 50 EUR por hora.
- Contingencia: 10%.

| Concepto | Horas | Costo EUR |
|---|---:|---:|
| Base effort | 150 | 7,500 |
| Contingency | 15 | 750 |
| Total | 165 | 8,250 |

## Mathematical Evaluation

El motor de evaluación realiza siete comprobaciones:

1. Horas base.
2. Horas de contingencia.
3. Horas totales.
4. Costos individuales.
5. Costo base.
6. Costo de contingencia.
7. Costo total.

Una consistencia matemática del 100% significa que las siete
comprobaciones fueron superadas.

No garantiza que las horas estimadas representen el esfuerzo
real de implementación.

## Presentation Reuse

Una vez generado un plan estructurado, el usuario puede cambiar
su nivel de detalle y formato mediante Change Presentation.

```mermaid
flowchart TD
    A[Existing Structured Plan] --> B[FastAPI Render Endpoint]
    B --> C[Pydantic Validation]
    C --> D[Calculation Engine]
    D --> E[Evaluation Engine]
    E --> F[Estimation Renderer]
    F --> G[Streamlit Presentation]
```

Las nueve combinaciones de presentación reutilizan el mismo plan.

- No generan una nueva estimación.
- No requieren reconstruir el prompt.
- No realizan llamadas adicionales a Claude.
- No modifican las horas ni los costos del proyecto.
- No consumen tokens adicionales del LLM.

## LLM Observability

El sidebar de Streamlit presenta:

- Estimation Mode.
- Provider.
- Model.
- Prompt Version.
- Input Tokens.
- Output Tokens.
- Total Tokens.
- Estimated API Cost.
- Total Latency.
- First Token Latency.
- Stop Reason.
- Message ID.
- Mathematical Consistency.
- Session Usage.

Los costos de inferencia se expresan en USD y son independientes
del costo estimado del proyecto en EUR.

El consumo acumulado corresponde a solicitudes exitosas
registradas durante la sesión de Streamlit.

El streaming ocurre entre Anthropic y el backend. Streamlit
recibe la respuesta completa una vez procesada.

## Experimental Results

Durante las pruebas de Standard Mode se identificaron
inconsistencias matemáticas.

Ejemplo observado:

| Metric | LLM result | Verified calculation |
|---|---:|---:|
| Base hours | 420 | 470 |
| Base cost | 21,000 EUR | 23,500 EUR |

Esta diferencia motivó la reintegración del motor de cálculos
deterministas en la nueva arquitectura.

Una prueba posterior utilizando Structured Mode produjo:

| Metric | Result |
|---|---:|
| Base hours | 496 |
| Contingency hours | 49.6 |
| Total hours | 545.6 |
| Base cost | 24,800 EUR |
| Total cost | 27,280 EUR |
| Input tokens | 1,718 |
| Output tokens | 1,515 |
| Total tokens | 3,233 |
| Estimated API cost | $0.009293 |
| Total latency | 20.30 s |
| First token latency | 4,056.72 ms |

Estos resultados corresponden a ejecuciones individuales.
No constituyen un benchmark estadístico ni garantizan
la precisión comercial de las estimaciones.

## Automated Testing

```powershell
uv run python -m pytest -q
```

Las pruebas cubren:

- Estructura del proyecto.
- Endpoints de FastAPI.
- Validación de entrada.
- Renderizado de prompts Jinja2.
- Inclusión de ejemplos de referencia.
- Selección de formatos y niveles de detalle.
- Validación de Structured Output.
- Cálculos deterministas.
- Consistencia matemática.
- Nueve combinaciones de presentación.
- Integración del backend mediante respuestas simuladas.
- Presentación sin llamadas adicionales al LLM.

Las pruebas automatizadas no requieren llamadas reales
a Anthropic.

## Continuous Integration

El workflow de GitHub Actions se encuentra en:

.github/workflows/tests.yml

Instala las dependencias y ejecuta las pruebas automatizadas.

## Academic Progress

### Session 02

- Python Project Setup.
- FastAPI.
- Anthropic Integration.
- Static Reference Context.

### Session 03

- Streamlit.
- LLM Streaming.
- Observability.
- Native Structured Output.
- Deterministic Calculations.
- Mathematical Evaluation.

### Pre-Session 04

- Product UI.
- Typed Input.
- Pydantic Enums.
- Jinja2 Prompt Templating.
- Prompt Versioning.
- Prompt Loader.
- FastAPI Integration.
- Automated Template Testing.

### Additional Improvements

- Integration of previous structured estimation capabilities.
- Phase-based project plans.
- Deterministic presentation rendering.
- Presentation reuse without additional LLM calls.
- Session observability.
- Integration and regression testing.
- Legacy code cleanup.

## Current Limitations

- Las estimaciones requieren revisión humana.
- Los ejemplos y las tarifas son ficticios.
- Las generaciones independientes pueden producir
  estimaciones diferentes.
- La evaluación verifica consistencia matemática,
  no precisión comercial.
- No existe validación semántica completa de solicitudes.
- No se implementa todavía RAG.
- El contexto de referencia es estático, sin caching explícito.
- Se utiliza exclusivamente el SDK nativo de Anthropic.
- No se implementa un wrapper multiproveedor ni fallback.
- No existe streaming HTTP hacia el navegador.
- Los resultados de sesión no tienen almacenamiento persistente.
- Las duraciones de las fases no constituyen un cronograma
  validado de ejecución.

## Status

- Application version: 0.3.0
- Prompt version: v1
- Academic stage: Pre-Session 04
- Project: LIDR AI Engineering

Proyecto académico desarrollado como parte del programa
LIDR AI Engineering.
