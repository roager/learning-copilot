# 🧠 LearningCopilot

**LearningCopilot** es un asistente inteligente para cumplimiento de capacitación construido con **Microsoft Foundry**, **Foundry IQ / RAG**, **FastAPI**, **OpenAPI** y **Vercel**.

Su objetivo es ayudar a equipos de **Learning, HR y Compliance** a analizar datos de capacitación, consultar políticas internas, detectar riesgos y generar recomendaciones fundamentadas.

---

## 🎯 Problema de negocio

Los equipos de Learning suelen necesitar responder preguntas que combinan información proveniente de distintas fuentes:

- ¿Qué porcentaje de empleados completó un curso obligatorio?
- ¿Cuántos empleados siguen pendientes?
- ¿Qué departamento concentra el mayor riesgo?
- ¿Qué porcentaje exige la política corporativa?
- ¿Estamos cumpliendo actualmente?
- ¿Qué tan urgente es el riesgo considerando la fecha límite?

Un modelo de lenguaje no debería inventar estas respuestas.

LearningCopilot separa responsabilidades:

- 📚 **Las políticas corporativas** se consultan mediante RAG.
- 📊 **Las métricas del LMS** se calculan de manera determinística con Python.
- 🔧 **Las herramientas externas** se consumen mediante OpenAPI.
- 🧠 **Microsoft Foundry** orquesta las capacidades y genera la respuesta final.

---

# 🚀 Ejemplo de uso

### Pregunta

> Analyze Information Security training compliance according to company policy.

### Resultado

LearningCopilot combina los datos actuales del LMS con la política de cumplimiento y obtiene:

| Métrica | Resultado |
|---|---:|
| 👥 Empleados asignados | 40 |
| ✅ Completados | 31 |
| ⏳ Pendientes | 9 |
| 📊 Completion rate | 77.5% |
| 🎯 Objetivo de política | 90% |
| 📉 Gap | -12.5 puntos porcentuales |
| 📅 Días hasta vencimiento | 3 |
| 🏢 Área con más pendientes | Sales |
| ⚠️ Riesgo | HIGH |
| ❌ Cumplimiento | Non-compliant |

La conclusión no proviene únicamente del modelo.

LearningCopilot recupera la política, consulta los datos reales mediante una herramienta y después combina ambas fuentes para generar el análisis.

---

## 🏗️ Arquitectura de la solución

![Arquitectura de LearningCopilot](learningcopilot-architecture.png)
```text
                       👤 Usuario
                           │
                           ▼
                  🧠 LearningCopilot
                  Microsoft Foundry
                           │
              ┌────────────┴────────────┐
              │                         │
              ▼                         ▼
       📚 Foundry IQ / RAG        🔧 OpenAPI Tool
       Política corporativa       LearningComplianceTool
              │                         │
              ▼                         ▼
       Azure AI Search            FastAPI / Vercel
              │                         │
              ▼                         ▼
       Evidencia política       analyze_training_data()
                                        │
                                        ▼
                             training_assignments.csv
              │                         │
              └────────────┬────────────┘
                           ▼
                     🤖 GPT-4.1-mini
                           │
                           ▼
                📋 Evaluación de riesgo

🧩 ¿Cómo funciona?
📚 1. RAG para políticas corporativas

La política de cumplimiento se encuentra almacenada como una fuente de conocimiento en Foundry IQ.

El documento es procesado e indexado mediante embeddings y Azure AI Search.

Esto permite que LearningCopilot recupere únicamente la información relevante cuando necesita responder una pregunta relacionada con políticas.

Por ejemplo:

🎯 Los cursos obligatorios deben alcanzar 90% o más de cumplimiento.
⚠️ Existe riesgo HIGH cuando quedan 5 días o menos y el cumplimiento es inferior al 85%.
🚨 Un curso vencido con empleados pendientes también se considera HIGH risk.

El modelo no memoriza la política.

La recupera cuando la necesita.

Pregunta
   ↓
Retrieval
   ↓
Fragmentos relevantes de la política
   ↓
Contexto
   ↓
GPT
   ↓
Respuesta fundamentada

Esto es RAG: Retrieval-Augmented Generation.

📊 2. Análisis determinístico de datos LMS

Los datos de ejemplo están almacenados en:

data/training_assignments.csv

La función:

analyze_training_data(course_name)

calcula:

👥 empleados asignados
✅ empleados completados
⏳ empleados pendientes
📊 porcentaje de cumplimiento
🏢 departamento con mayor número de pendientes
📅 fecha límite
⏱️ días restantes hasta vencimiento

Estos cálculos se realizan con Python, no con el LLM.

Esto permite separar claramente:

🧠 El modelo interpreta.
🔧 La herramienta calcula.

🔌 3. OpenAPI Tool

La función de análisis se expone mediante FastAPI:

POST /tools/analyze-training
Request
{
  "course_name": "Information Security"
}
Response
{
  "course": "Information Security",
  "assigned": 40,
  "completed": 31,
  "pending": 9,
  "completion_rate": 77.5,
  "highest_pending_department": "Sales",
  "due_date": "2026-08-22",
  "days_until_due": 3
}

La API está desplegada en Vercel y registrada en Microsoft Foundry como una OpenAPI Tool.

🧠 4. Orquestación del agente

LearningCopilot decide qué capacidades necesita para responder.

Ante una pregunta de cumplimiento puede:

📚 Recuperar la política aplicable mediante Foundry IQ.
🔧 Consultar los datos actuales mediante LearningComplianceTool.
📊 Comparar el dato operacional con el objetivo de política.
➖ Calcular el gap.
⚠️ Clasificar el riesgo.
💡 Generar una recomendación de negocio.

Ejemplo:

Política
Target = 90%
        +
Datos LMS
Completion = 77.5%
Days until due = 3
        ↓
LearningCopilot
        ↓
Gap = -12.5 pp
Risk = HIGH
Status = NON-COMPLIANT
🛠️ Tecnologías
Componente	Tecnología
🧠 Plataforma de agentes	Microsoft Foundry
🤖 Modelo	GPT-4.1-mini
📚 RAG / Knowledge	Foundry IQ
🔎 Retrieval	Azure AI Search
🧬 Embeddings	text-embedding-3-small
🔧 API de herramientas	FastAPI
🔌 Contrato de herramientas	OpenAPI
☁️ Deployment	Vercel
🔐 Autenticación	Microsoft Entra ID / Managed Identity
🐍 Lenguaje	Python
🧪 Testing	pytest
📁 Estructura del proyecto
learning-copilot/
│
├── data/
│   ├── courses.csv
│   ├── departments.csv
│   ├── employees.csv
│   └── training_assignments.csv
│
├── policies/
│   ├── learning_compliance_policy.md
│   └── learning_compliance_policy.pdf
│
├── src/
│   ├── agent_tools.py
│   ├── api.py
│   ├── foundry_agent.py
│   ├── index.py
│   ├── run_agent.py
│   └── tools.py
│
├── tests/
│   ├── test_api.py
│   ├── test_foundry_agent.py
│   └── test_tools.py
│
├── .env.example
├── .gitignore
├── .python-version
├── requirements.txt
└── README.md
⚙️ Instalación local
1️⃣ Instalar dependencias
pip install -r requirements.txt
2️⃣ Autenticarse en Azure
az login

El proyecto utiliza DefaultAzureCredential, evitando almacenar credenciales directamente en el código.

3️⃣ Configurar el endpoint del agente
FOUNDRY_AGENT_ENDPOINT=

Nunca deben almacenarse tokens, secretos o credenciales dentro del repositorio.

▶️ Ejecutar LearningCopilot

Ejemplo:

python -m src.run_agent "Analyze Information Security training compliance according to company policy."
🌐 Ejecutar FastAPI
uvicorn src.api:app --reload

Swagger:

http://127.0.0.1:8000/docs

OpenAPI:

http://127.0.0.1:8000/openapi.json
🧪 Pruebas

Ejecutar:

pytest tests/

Actualmente la solución cuenta con pruebas automatizadas para:

✅ cálculo de métricas LMS
✅ cursos inexistentes
✅ completion rate
✅ fechas límite
✅ días restantes
✅ cursos vencidos
✅ respuestas FastAPI
✅ esquema OpenAPI
✅ cliente Foundry mediante mocks
✅ prevención de llamadas de red reales durante unit tests
🎭 Escenarios diseñados
Curso	Resultado esperado
🔐 Information Security	🔴 HIGH
📜 Code of Conduct	🟠 MEDIUM
📊 Excel Advanced	🟢 LOW

Todos los datos utilizados son ficticios.

💬 Preguntas para demo
Evaluación completa
Analyze Information Security training compliance according to company policy.
Solo política / RAG
What is the mandatory training completion target according to company policy?
Solo datos
Which department has the most pending Information Security assignments?
Prueba fuera de alcance
What is our bonus policy?

En el último caso, LearningCopilot debe indicar que no existe evidencia disponible, en lugar de inventar una política.

🔐 Seguridad y buenas prácticas

La solución incluye:

🔒 credenciales excluidas del repositorio
🪪 autenticación mediante Microsoft Entra ID
🤖 Managed Identity para comunicación entre servicios Azure
📊 cálculos determinísticos fuera del LLM
📚 respuestas de política fundamentadas en evidencia
🚫 manejo explícito de cursos inexistentes
🧪 pruebas sin llamadas reales a servicios Azure
👥 datos de empleados completamente ficticios
⚠️ Limitaciones

LearningCopilot es una demostración académica y no un LMS de producción.

Actualmente:

los datos LMS viven en archivos CSV
no existe conexión directa con un LMS productivo
la política corporativa es ficticia
no existe autenticación de usuarios finales
el dataset es pequeño
no existen operaciones de escritura sobre sistemas empresariales
🔮 Próximos pasos

LearningCopilot podría evolucionar para incorporar:

🔗 integración con SAP SuccessFactors Learning
👥 autenticación y roles
🌎 políticas por país o unidad de negocio
📈 tendencias históricas de cumplimiento
🔔 recordatorios y acciones de remediación
✅ aprobación humana antes de acciones sensibles
📊 dashboards de Learning Analytics
💬 integración con Microsoft Teams
📱 integración con WhatsApp Business
🤝 múltiples agentes especializados
🎓 Propósito académico

LearningCopilot fue desarrollado como proyecto final de un programa de fundamentos de agentes de IA.

El proyecto demuestra cómo combinar:

📚 Retrieval + 🔧 Tools + 🔌 APIs + 🧠 Agentic Reasoning

para resolver un problema empresarial concreto de forma reproducible, explicable y fundamentada en evidencia.

✨ Idea central

El LLM interpreta.
RAG consulta conocimiento.
Las herramientas calculan.
El agente decide cómo combinarlo.