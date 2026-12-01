# AI Project Estimator — LIDR AI Engineering

## Descripción

Aplicación desarrollada con Python, FastAPI, Streamlit y Anthropic
Claude para generar estimaciones preliminares de proyectos de software
utilizando un enfoque CAG (Cache-Augmented Generation).

El sistema recibe una descripción o transcripción de una reunión con
un cliente, incorpora estimaciones históricas ficticias como contexto
y genera una propuesta con tareas, horas, costos, equipo recomendado,
riesgos y supuestos.

La aplicación incorpora dos modalidades de generación: una tradicional
mediante streaming y otra estructurada, con validación de datos y
cálculos matemáticos deterministas realizados por Python.

**Este proyecto es un ejercicio académico. Las estimaciones no
representan cotizaciones comerciales verificadas.**

## Tecnologías

- Python 3.13
- FastAPI
- Uvicorn
- Streamlit
- Pydantic y Pydantic Settings
- Anthropic Claude Haiku 4.5
- Decimal — Python Standard Library
- Pytest
- GitHub Actions
- uv (gestor de dependencias)

## Funcionalidades

### Backend — FastAPI

- Endpoint de salud.
- Generación de estimaciones mediante Claude.
- Validación de solicitudes con Pydantic.
- Documentación interactiva mediante Swagger.
- Configuración mediante variables de entorno.

### Frontend — Streamlit

- Interfaz conversacional.
- Historial de mensajes durante la sesión.
- Streaming de respuestas en tiempo real.
- Selector de modalidad de estimación.
- Visualización del contexto y system prompt.
- Monitoreo de consumo de tokens.
- Monitoreo de latencia.
- Estimación de costos de inferencia.
- Seguimiento del consumo acumulado durante la sesión.
- Visualización de resultados de evaluación matemática.

## Arquitectura

```text
ai-project-estimator/
├── .github/
│   └── workflows/
│       └── tests.yml
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── routers/
│   │   ├── __init__.py
│   │   └── estimations.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── llm_service.py
│   │   ├── pricing.py
│   │   ├── estimation_calculator.py
│   │   ├── estimation_renderer.py
│   │   └── evaluation.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── estimation.py
│   │   └── project_plan.py
│   └── context/
│       ├── __init__.py
│       └── examples.py
├── tests/
│   ├── test_api.py
│   ├── test_structure.py
│   └── test_estimation.py
├── streamlit_app.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

### Responsabilidades

| Componente | Responsabilidad |
|---|---|
| main.py | Inicialización de FastAPI y registro de rutas. |
| config.py | Carga y validación de variables de entorno. |
| estimations.py | Procesamiento de solicitudes HTTP. |
| llm_service.py | Integración con Claude, prompts y streaming. |
| pricing.py | Estimación del costo de inferencia en USD. |
| estimation_calculator.py | Cálculos deterministas de horas y costos del proyecto. |
| estimation_renderer.py | Generación del documento Markdown. |
| evaluation.py | Validación de consistencia matemática. |
| estimation.py | Validación de solicitudes y respuestas HTTP. |
| project_plan.py | Esquema estructurado de proyectos y tareas. |
| examples.py | Estimaciones ficticias utilizadas como contexto. |
| streamlit_app.py | Interfaz conversacional y observabilidad. |

## Instalación

### 1. Requisitos

- Python 3.13.
- uv.
- Una clave API válida de Anthropic.

### 2. Instalar las dependencias

Desde la raíz del proyecto:

```powershell
uv sync
```

En Windows, si aparecen errores relacionados con hardlinks:

```powershell
$env:UV_LINK_MODE = "copy"
uv sync
```

### 3. Configurar las variables de entorno

Crear un archivo `.env` a partir de `.env.example`
y completar los valores:

```dotenv
ANTHROPIC_API_KEY=tu_clave_privada
LLM_PROVIDER=anthropic
LLM_MODEL=claude-haiku-4-5-20251001
APP_ENV=development
LOG_LEVEL=DEBUG
```

**Seguridad:** nunca publicar `.env` ni compartir las claves API.
Este archivo está excluido mediante `.gitignore`.

## Ejecutar la aplicación

### Opción 1 — FastAPI Backend

Desde la raíz del proyecto:

```powershell
uv run uvicorn app.main:app --reload
```

Servidor local:

http://127.0.0.1:8000

Documentación Swagger:

http://127.0.0.1:8000/docs

### Opción 2 — Streamlit Frontend

Desde la raíz del proyecto:

```powershell
uv run streamlit run streamlit_app.py
```

Interfaz local:

http://localhost:8501

En esta versión, Streamlit utiliza directamente la capa de servicios
de Python. No requiere que el servidor FastAPI esté ejecutándose
simultáneamente.

## Endpoints

### GET /health

Comprueba que la aplicación está funcionando.

Respuesta esperada:

```json
{
  "status": "healthy"
}
```

### POST /api/v1/estimate

Recibe una descripción de un proyecto y genera una estimación
mediante Claude.

Ejemplo de solicitud:

```json
{
  "transcription": "En la reunión, el cliente explicó que necesita desarrollar un sistema CRM para gestionar contactos, oportunidades de ventas, seguimiento comercial y reportes. Requiere autenticación para 20 vendedores y un dashboard para los gerentes."
}
```

Formato de respuesta:

```json
{
  "estimation": "Estimación generada por Claude...",
  "model": "claude-haiku-4-5-20251001",
  "provider": "anthropic"
}
```

La transcripción debe contener al menos 50 caracteres.
Las solicitudes que no cumplan esta regla reciben HTTP 422.

El endpoint conserva la modalidad tradicional de generación.
La modalidad estructurada está disponible desde Streamlit.

## Arquitectura CAG

El proyecto utiliza tres estimaciones ficticias de referencia:

1. Sistema de gestión de inventarios.
2. Sitio web corporativo.
3. CRM empresarial.

Estas referencias están definidas en `app/context/examples.py`.

El servicio las incorpora al system prompt junto con las
instrucciones de estimación antes de llamar a Claude.

Esta implementación académica utiliza contexto estático
incorporado al prompt, siguiendo el enfoque CAG del ejercicio.

No implementa todavía una base de datos vectorial,
prompt caching explícito ni un KV-cache persistente propio.

## Modalidades de estimación

### Standard Mode

Claude genera la estimación completa en Markdown.

El modelo es responsable de:

- Interpretar los requisitos.
- Identificar las tareas.
- Estimar las horas.
- Calcular costos y contingencias.
- Generar la presentación final.

Las respuestas se muestran progresivamente mediante streaming.

### Structured Mode

Claude genera datos estructurados utilizando un esquema Pydantic.

El modelo es responsable de:

- Interpretar los requisitos.
- Identificar las tareas.
- Estimar las horas base.
- Recomendar el equipo.
- Identificar riesgos y supuestos.

Python es responsable de:

- Validar los datos recibidos.
- Calcular las horas totales.
- Calcular costos individuales.
- Aplicar tarifas y contingencias.
- Evaluar la consistencia matemática.
- Generar el documento Markdown.

La respuesta se recibe mediante streaming, pero el documento final
se presenta después de completar la validación y los cálculos.

Ambas modalidades requieren una sola generación del LLM por
estimación.

## Flujo de procesamiento estructurado

```mermaid
flowchart TD
    A[Meeting transcription] --> B[Streamlit]
    B --> C[LLM Service]
    C --> D[Claude + CAG Context]
    D --> E[Structured JSON]
    E --> F[Pydantic Validation]
    F --> G[Calculation Engine]
    G --> H[Evaluation Engine]
    H --> I[Estimation Renderer]
    I --> J[Streamlit Output]
```

## Calculation Engine

Durante las pruebas iniciales se identificaron inconsistencias
en las operaciones matemáticas realizadas por el LLM.

Como mejora propia, se implementó un motor de cálculos
deterministas utilizando Python y Decimal.

Configuración inicial:

- Tarifa de referencia: 50 EUR por hora.
- Contingencia: 10%.

Ejemplo:

| Concepto | Horas | Costo EUR |
|---|---:|---:|
| Backend | 60 | 3,000.00 |
| Frontend | 40 | 2,000.00 |
| Contingencia | 10 | 500.00 |
| Total | 110 | 5,500.00 |

Los cálculos se realizan localmente y no requieren
llamadas adicionales al LLM.

## Evaluation Engine

El motor de evaluación realiza siete comprobaciones:

1. Horas base.
2. Horas de contingencia.
3. Horas totales.
4. Costos individuales.
5. Costo base.
6. Costo de contingencia.
7. Costo total.

Los resultados se presentan en el sidebar de Streamlit.

Una puntuación del 100% significa que las siete comprobaciones
matemáticas fueron superadas. No significa que el esfuerzo
estimado por el modelo sea necesariamente preciso.

El sistema también rechaza respuestas estructuradas incompletas
o que no cumplen con el esquema requerido.

El módulo incluye una utilidad local para comparar la variación
de horas entre estimaciones, reservada para futuras mejoras.

## LLM Observability

La interfaz registra las siguientes métricas:

| Métrica | Descripción |
|---|---|
| Provider | Proveedor del modelo. |
| Model | Modelo utilizado. |
| Generation mode | Modalidad de generación. |
| Input tokens | Tokens de entrada. |
| Output tokens | Tokens de salida. |
| Total tokens | Consumo total de tokens. |
| Estimated API cost | Costo estimado de inferencia en USD. |
| Time to first token | Tiempo hasta el primer fragmento de texto. |
| Total latency | Duración de la generación medida por el servicio LLM. |
| Stop reason | Motivo de finalización. |
| Message ID | Identificador del mensaje del proveedor. |

También se registra el consumo acumulado de las solicitudes
completadas durante la sesión de Streamlit.

Los costos de inferencia se calculan utilizando tarifas de
referencia del modelo configurado. No representan necesariamente
el importe final facturado por el proveedor.

El costo de inferencia en USD es independiente del costo
estimado del proyecto en EUR.

## Resultados experimentales

Se utilizó una misma descripción de un proyecto CRM para
comparar las modalidades Standard y Structured.

Modelo: `claude-haiku-4-5-20251001`.

| Métrica | Standard | Structured |
|---|---:|---:|
| Input tokens | 800 | 1,549 |
| Output tokens | 1,501 | 697 |
| Total tokens | 2,301 | 2,246 |
| Estimated API cost | $0.008305 | $0.005034 |
| Time to first token | 730.99 ms | 2,117.33 ms |
| Total latency | 13,517.91 ms | 9,714.54 ms |
| Stop reason | end_turn | end_turn |

En estas ejecuciones se observó:

- Reducción del 53.6% en tokens de salida.
- Reducción del 39.4% en el costo estimado de inferencia.
- Reducción del 28.1% en la latencia total del servicio LLM.
- Validación matemática de 7/7 comprobaciones en modo Structured.

Estos resultados corresponden a ejecuciones individuales
y no constituyen un benchmark estadístico.

La generación estructurada no elimina la variabilidad de las
horas propuestas por el modelo. Su objetivo principal es
separar la estimación del esfuerzo de los cálculos matemáticos.

## Pruebas automatizadas

Ejecutar desde la raíz del proyecto:

```powershell
uv run python -m pytest -q
```

Resultado local:

```text
10 passed
```

Las pruebas cubren aspectos de:

- Estructura de la aplicación.
- Endpoints de FastAPI.
- Validación de solicitudes.
- Cálculo de horas totales.
- Cálculo de contingencias.
- Costos individuales.
- Validación de horas incorrectas.
- Consistencia matemática.
- Detección de costos incorrectos.

Las pruebas automatizadas no requieren realizar llamadas
reales a Anthropic.

## Continuous Integration

El proyecto incluye un workflow de GitHub Actions ubicado en:

```text
.github/workflows/tests.yml
```

El workflow instala las dependencias y ejecuta las pruebas
automatizadas del proyecto.

## Pruebas manuales realizadas

### FastAPI

- Inicio del servidor: correcto.
- GET /health: HTTP 200.
- Acceso a Swagger /docs: HTTP 200.
- POST /api/v1/estimate: HTTP 200.
- Solicitudes con menos de 50 caracteres: HTTP 422.

### Streamlit

- Inicio de la aplicación: correcto.
- Chat e historial de sesión: correcto.
- Streaming en Standard Mode: correcto.
- Generación estructurada: correcta.
- Validación Pydantic: correcta.
- Cálculos deterministas: correctos.
- Mathematical Evaluation: 7/7 comprobaciones.
- Métricas de tokens y latencia: correctas.
- Monitoreo de costos: correcto.
- Visualización del contexto CAG: correcta.

## Progreso académico

### Sesión 2 — Backend y CAG

- Configuración del proyecto Python.
- Implementación de FastAPI.
- Integración con Anthropic.
- Contexto estático de estimaciones ficticias.
- Validación de solicitudes.
- Pruebas automatizadas iniciales.

### Sesión 3 — Streamlit y Streaming

Requisitos del laboratorio implementados:

- Interfaz conversacional con Streamlit.
- Historial de mensajes mediante session state.
- Streaming de respuestas del LLM.
- Reutilización del contexto CAG.
- Configuración segura mediante variables de entorno.
- Visualización del system prompt y ejemplos.
- Observabilidad de tokens y latencia.

### Mejoras propias de la Sesión 3

- Monitoreo de costos de inferencia.
- Seguimiento del consumo acumulado.
- Structured Output.
- Calculation Engine.
- Estimation Renderer.
- Evaluation Engine.
- Pruebas matemáticas automatizadas.

Estas mejoras surgieron de inconsistencias detectadas durante
las pruebas del comportamiento del LLM.

## Limitaciones actuales

- Las estimaciones requieren revisión humana.
- Las tarifas de referencia son ficticias.
- Las horas propuestas por el LLM pueden variar entre ejecuciones.
- El historial de Streamlit no tiene persistencia externa.
- Las solicitudes se procesan de manera independiente.
- El endpoint FastAPI conserva la generación tradicional.
- La evaluación matemática no mide la precisión real del esfuerzo.
- No se implementa todavía caching persistente ni fallback
  entre proveedores.

## Próximos pasos

Reservados para futuras sesiones del programa:

- Explorar abstracción de proveedores mediante LiteLLM.
- Explorar mecanismos de caching.
- Integrar streaming HTTP entre frontend y backend.
- Explorar Docker y Docker Compose.
- Ampliar las estrategias de evaluación de estimaciones.
- Explorar arquitecturas RAG cuando corresponda al programa.

## Estado

**Versión:** 0.2.0

**Etapa:** Sesión 3 — LIDR AI Engineering.

**Pruebas automatizadas locales:** 10/10 aprobadas.

**Estado funcional:** Backend, Streamlit, streaming,
observabilidad, generación estructurada y evaluación
matemática implementados y probados localmente.

---

Proyecto académico desarrollado como parte del programa
LIDR AI Engineering.
