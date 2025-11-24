# 🏗️ Arquitectura del Sistema - VitalBot

## 📋 Tabla de Contenidos
1. [Diagrama General](#diagrama-general)
2. [Stack Tecnológico](#stack-tecnológico)
3. [Estructura de Tabs](#estructura-de-tabs)
4. [Flujo de Procesamiento](#flujo-de-procesamiento)
5. [Componentes Principales](#componentes-principales)
6. [Flujo de Seguridad](#flujo-de-seguridad)
7. [Capas del Sistema](#capas-del-sistema)

---

## 📊 Diagrama General

```
┌─────────────────────────────────────────────────────────────────┐
│                    VITALBOT - ARQUITECTURA COMPLETA             │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  INTERFAZ USUARIO (Streamlit) - 7 TABS                  │   │
│  │                                                          │   │
│  │  ┌─────────────┬─────────────┬─────────────┐            │   │
│  │  │ Tab 1       │ Tab 2       │ Tab 3       │            │   │
│  │  │ Chat Básico │ Historial   │ Métricas    │            │   │
│  │  └─────────────┴─────────────┴─────────────┘            │   │
│  │  ┌─────────────┬─────────────┬─────────────┐            │   │
│  │  │ Tab 4       │ Tab 5       │ Tab 6       │            │   │
│  │  │ Evaluación  │ Analytics   │ Agent IA    │            │   │
│  │  └─────────────┴─────────────┴─────────────┘            │   │
│  │  ┌─────────────────────────────────────────┐            │   │
│  │  │ Tab 7: Dashboard Inteligencia           │            │   │
│  │  │ (4 sub-tabs: Observabilidad, Trazab.,  │            │   │
│  │  │  Seguridad, Escalabilidad)              │            │   │
│  │  └─────────────────────────────────────────┘            │   │
│  └──────────────────────────────────────────────────────────┘   │
│                           ↓                                     │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  CAPA DE VALIDACIÓN Y SEGURIDAD                          │   │
│  │  ├── Sanitización de inputs                             │   │
│  │  ├── Detección de inyecciones                           │   │
│  │  ├── Rate limiting (60 req/min)                         │   │
│  │  ├── Protección de datos sensibles                      │   │
│  │  ├── Filtrado ético                                     │   │
│  │  └── Validación de outputs                              │   │
│  └──────────────────────────────────────────────────────────┘   │
│                           ↓                                     │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  CAPA DE OBSERVABILIDAD Y TRAZABILIDAD                   │   │
│  │  ├── Logging estructurado (15+ métricas)               │   │
│  │  ├── Trace IDs únicos (UUID)                            │   │
│  │  ├── Audit trail completo                              │   │
│  │  └── Decision logging                                   │   │
│  └──────────────────────────────────────────────────────────┘   │
│                           ↓                                     │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  MOTOR DE PROCESAMIENTO                                  │   │
│  │  ├── Hybrid Search:                                      │   │
│  │  │   ├─ BM25 (búsqueda léxica)                          │   │
│  │  │   ├─ Vector Search (embeddings)                      │   │
│  │  │   └─ Reranking por relevancia                        │   │
│  │  ├── LangChain Agent:                                    │   │
│  │  │   ├─ Tool selection                                  │   │
│  │  │   ├─ Tool execution                                  │   │
│  │  │   └─ Agent loop                                      │   │
│  │  ├── OpenAI GPT-4o:                                      │   │
│  │  │   ├─ Generación de respuestas                        │   │
│  │  │   ├─ Razonamiento contextual                         │   │
│  │  │   └─ Scoring de confianza                            │   │
│  │  └── Evaluación RAG:                                     │   │
│  │      ├─ Relevancia                                      │   │
│  │      ├─ Fidelidad                                       │   │
│  │      └─ Precision contextual                            │   │
│  └──────────────────────────────────────────────────────────┘   │
│                           ↓                                     │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  CAPA DE MONITOREO DE ESCALABILIDAD                      │   │
│  │  ├── CPU, Memory, Threads en tiempo real               │   │
│  │  ├── Percentiles de respuesta (P95, P99)               │   │
│  │  ├── Throughput y success rate                         │   │
│  │  └── Health status del sistema                         │   │
│  └──────────────────────────────────────────────────────────┘   │
│                           ↓                                     │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  ALMACENAMIENTO                                          │   │
│  │  ├── Session Memory: Conversaciones activas             │   │
│  │  ├── ChromaDB: Vector embeddings                        │   │
│  │  ├── Logs: Auditoría y observabilidad                  │   │
│  │  └── Metrics Cache: Últimas 100 operaciones            │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Stack Tecnológico

### Versiones Críticas

| Componente | Versión | Propósito | Crítico |
|-----------|---------|----------|---------|
| **Python** | 3.11.9 | Runtime | ✅ |
| **Streamlit** | 1.41.1 | Frontend/UI | ✅ |
| **LangChain** | 0.1.20 | Orquestación de agentes | ✅ |
| **OpenAI** | 1.3.0 | API GPT-4o | ✅ |
| **Chromadb** | 0.4.22 | Vector store | ✅ |
| **Plotly** | 5.18.0 | Gráficos interactivos | ⚠️ |
| **Pandas** | 2.1.4 | Manipulación de datos | ⚠️ |
| **Numpy** | 1.26.3 | Operaciones numéricas | ⚠️ |
| **psutil** | 7.1.3 | Métricas del sistema | ✅ |
| **python-dotenv** | 1.0.0 | Gestión de .env | ✅ |

**⚠️ IMPORTANTE:** Las versiones exactas son críticas. Instalar con:
```bash
pip install -r requirements.txt
```

---

## 📁 Estructura de Tabs

### Tab 1: Chat Básico
```
┌─────────────────────────────────────┐
│ 🔍 CONSULTA DE INFORMACIÓN          │
├─────────────────────────────────────┤
│                                     │
│ Buscador de Documentos              │
│ [Seleccionar documento ▼]           │
│ [Generar embeddings]                │
│                                     │
│ ┌────────────────────────────────┐  │
│ │ Escribe tu pregunta aquí        │  │
│ │ (máx 5000 caracteres)           │  │
│ └────────────────────────────────┘  │
│ [ENVIAR]                            │
│                                     │
│ Respuesta:                          │
│ ┌────────────────────────────────┐  │
│ │ [Respuesta generada por GPT]    │  │
│ │ Confianza: 0.95                 │  │
│ │ Tiempo: 0.45s                   │  │
│ └────────────────────────────────┘  │
│                                     │
└─────────────────────────────────────┘
```

**Funcionalidad:**
- Selección de documentos
- Generación de embeddings
- Entrada de consultas
- Procesamiento con Hybrid Search
- Generación de respuestas con GPT-4o
- Visualización de métricas

---

### Tab 2: Historial
```
┌─────────────────────────────────────┐
│ 📚 HISTORIAL DE CONVERSACIONES      │
├─────────────────────────────────────┤
│                                     │
│ [Limpiar Historial] [Exportar]      │
│                                     │
│ ┌────────────────────────────────┐  │
│ │ Usuario: "¿Horario?"            │  │
│ │ Bot: "Atiende 8-20h"            │  │
│ │ Tiempo: 0.45s | Conf: 0.95      │  │
│ ├────────────────────────────────┤  │
│ │ Usuario: "¿Ubicación?"          │  │
│ │ Bot: "Calle Principal 123"      │  │
│ │ Tiempo: 0.38s | Conf: 0.92      │  │
│ └────────────────────────────────┘  │
│                                     │
└─────────────────────────────────────┘
```

**Funcionalidad:**
- Almacenamiento de conversaciones
- Visualización de histórico
- Exportación de conversaciones
- Limpieza de memoria

---

### Tab 3: Métricas
```
┌─────────────────────────────────────┐
│ 📊 EVALUACIÓN RAG                   │
├─────────────────────────────────────┤
│                                     │
│ ┌──────────────┐  ┌──────────────┐ │
│ │ Relevancia   │  │ Fidelidad    │ │
│ │   8.5/10     │  │   9.2/10     │ │
│ └──────────────┘  └──────────────┘ │
│ ┌──────────────┐  ┌──────────────┐ │
│ │ Precisión    │  │ Success Rate │ │
│ │   0.89       │  │    98%       │ │
│ └──────────────┘  └──────────────┘ │
│                                     │
│ [Gráfico: Evolución de métricas]   │
│ [Tabla de datos detallados]         │
│                                     │
└─────────────────────────────────────┘
```

**Funcionalidad:**
- Cálculo de métricas RAG
- Scoring de calidad
- Evolución de métricas
- Exportación de reportes

---

### Tab 4: Evaluación
```
┌─────────────────────────────────────┐
│ 🧪 EVALUACIÓN SISTEMÁTICA           │
├─────────────────────────────────────┤
│                                     │
│ Conjunto de Pruebas:                │
│ [Cargar dataset] [Test 1] [Test 2]  │
│                                     │
│ ┌────────────────────────────────┐  │
│ │ Query: "¿Cómo es...?"           │  │
│ │ Expected: "Respuesta"           │  │
│ │ Generated: "Respuesta"          │  │
│ │ Status: ✅ PASS                 │  │
│ ├────────────────────────────────┤  │
│ │ Test 2: ✅                      │  │
│ │ Test 3: ❌ FAIL                 │  │
│ │ Test 4: ✅                      │  │
│ └────────────────────────────────┘  │
│                                     │
│ Summary: 3/4 passed (75%)           │
│                                     │
└─────────────────────────────────────┘
```

**Funcionalidad:**
- Carga de datasets de prueba
- Ejecución de tests
- Validación de respuestas
- Reportes de éxito/fallo

---

### Tab 5: Analytics
```
┌─────────────────────────────────────┐
│ 📈 ANALYTICS Y EXPORTACIÓN           │
├─────────────────────────────────────┤
│                                     │
│ ┌──────────────────────────────┐    │
│ │ ▮▮▮▮▮▮▮▮▮▮ Response Time     │    │
│ │ ▮▮▮▮▮▮▮▮▮▯ Success Rate      │    │
│ │ ▮▮▮▮▮▯▯▯▯▯ Accuracy         │    │
│ └──────────────────────────────┘    │
│                                     │
│ [Exportar CSV] [Exportar JSON]      │
│ [Generar PDF] [Copiar tabla]        │
│                                     │
│ Tabla de datos (últimas 50 rows)    │
│ [scroll...]                         │
│                                     │
└─────────────────────────────────────┘
```

**Funcionalidad:**
- Visualización de tendencias
- Exportación en múltiples formatos
- Análisis de datos
- Integración con LangSmith

---

### Tab 6: VitalBot Agent
```
┌─────────────────────────────────────┐
│ 🤖 VITALBOT AGENT - IA AVANZADO      │
├─────────────────────────────────────┤
│                                     │
│ Sistema: Agente conversacional      │
│ Modelo: GPT-4o                      │
│ Modo: Razonamiento iterativo        │
│                                     │
│ ┌────────────────────────────────┐  │
│ │ Chat conversacional             │  │
│ │ [Mensajes previos...]           │  │
│ │                                 │  │
│ │ Tú: "¿Puedes ayudarme?"         │  │
│ │                                 │  │
│ │ Agent: "Por supuesto..."        │  │
│ │ [Procesamiento...]              │  │
│ │ [Generando respuesta...]        │  │
│ │                                 │  │
│ └────────────────────────────────┘  │
│ [Enviar]                            │
│                                     │
└─────────────────────────────────────┘
```

**Funcionalidad:**
- Conversación multi-turno
- Razonamiento del agente
- Tool calling dinámico
- Respuestas contextuales

---

### Tab 7: Dashboard Inteligencia
```
┌─────────────────────────────────────────────────────┐
│ 🔍 DASHBOARD - INTELIGENCIA Y MONITOREO             │
├─────────────────────────────────────────────────────┤
│                                                     │
│ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐              │
│ │📊Obs.│ │🔎Tra.│ │🛡️Seg.│ │⚡Esc.│              │
│ └──────┘ └──────┘ └──────┘ └──────┘              │
│                                                     │
├─────────────────────────────────────────────────────┤
│ SUB-TAB: OBSERVABILIDAD                             │
│ ┌──────────────────────────────────────────────┐   │
│ │ Interacciones Registradas: 42                │   │
│ │ Response Time Promedio: 0.43s                │   │
│ │ Tasa de Éxito: 98%                           │   │
│ │ Sistema: ✅ HEALTHY                          │   │
│ │                                              │   │
│ │ [Gráfico: Evolución de tiempos]              │   │
│ │ [DataFrame: Últimas 10 interacciones]        │   │
│ └──────────────────────────────────────────────┘   │
│                                                     │
├─────────────────────────────────────────────────────┤
│ SUB-TAB: TRAZABILIDAD                               │
│ ┌──────────────────────────────────────────────┐   │
│ │ Trace ID: 550e8400-e29b-41d4-a716...        │   │
│ │ Audit Trail: 42 registros                    │   │
│ │ Confianza Promedio: 0.91                     │   │
│ │ Decisiones Revisión: 2                       │   │
│ │                                              │   │
│ │ [DataFrame: Audit trail completo]            │   │
│ │ [Gráfico: Distribución de confianza]         │   │
│ └──────────────────────────────────────────────┘   │
│                                                     │
├─────────────────────────────────────────────────────┤
│ SUB-TAB: SEGURIDAD                                  │
│ ┌──────────────────────────────────────────────┐   │
│ │ Solicitudes Bloqueadas: 3                    │   │
│ │ Validaciones: ✅ 6 checks activos            │   │
│ │ Rate Limit: 60/min (12 activas)              │   │
│ │ Datos Sensibles Detectados: 0                │   │
│ │                                              │   │
│ │ ☑ Sanitización                               │   │
│ │ ☑ Inyección                                  │   │
│ │ ☑ Rate Limit                                 │   │
│ │ ☑ Datos Sensibles                            │   │
│ │ ☑ Filtro Ético                               │   │
│ │ ☑ Validación Salida                          │   │
│ └──────────────────────────────────────────────┘   │
│                                                     │
├─────────────────────────────────────────────────────┤
│ SUB-TAB: ESCALABILIDAD                              │
│ ┌──────────────────────────────────────────────┐   │
│ │ CPU: 22% | Memory: 285 MB | Threads: 8      │   │
│ │ Health: ✅ HEALTHY                           │   │
│ │ P95: 0.51s | P99: 0.67s                      │   │
│ │ Throughput: 20 req/min                       │   │
│ │                                              │   │
│ │ [Gráfico: CPU y Memory over time]            │   │
│ │ [Gráfico: Percentiles de respuesta]          │   │
│ │ [Recomendaciones de optimización]            │   │
│ └──────────────────────────────────────────────┘   │
│                                                     │
└─────────────────────────────────────────────────────┘
```

**Funcionalidad:**
- 4 sub-tabs de monitoreo
- Observabilidad: 15+ métricas capturadas
- Trazabilidad: Audit trail con trace IDs
- Seguridad: 6 capas de validación
- Escalabilidad: CPU, memory, percentiles

---

## 🔄 Flujo de Procesamiento

### Flujo Completo de una Consulta

```
┌─────────────────────────────────────────────────────────┐
│ 1. USUARIO ESCRIBE CONSULTA EN TAB 1                   │
│    Input: "¿Cuál es el horario de atención?"           │
│    Límite: 5000 caracteres                             │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 2. VALIDACIÓN DE SEGURIDAD                             │
│    ├─ Sanitización: Remover caracteres peligrosos      │
│    ├─ Injection Detection: Detectar inyecciones        │
│    ├─ Rate Limiting: Verificar límite (60 req/min)    │
│    └─ Sensitive Data Check: Detectar PII               │
│    Status: ✅ PASS                                      │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 3. CREAR TRACE ID PARA TRAZABILIDAD                    │
│    Trace ID: "550e8400-e29b-41d4-a716-446655440000"   │
│    Timestamp: 2025-11-24 14:30:45.123                  │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 4. INICIAR LOGGING DE OBSERVABILIDAD                   │
│    ├─ timestamp                                         │
│    ├─ user_id                                           │
│    ├─ query_sanitized                                   │
│    └─ trace_id                                          │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 5. HYBRID SEARCH (Búsqueda Inteligente)                │
│    ├─ BM25 Search: Búsqueda léxica (exacta)           │
│    ├─ Vector Search: Búsqueda semántica (embeddings)  │
│    └─ Reranking: Ordenar por relevancia               │
│    Result: [doc1 (0.95), doc2 (0.87), doc3 (0.76)]   │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 6. LANGCHAIN AGENT ORCHESTRATION                       │
│    ├─ Tool Selection: Elegir herramientas             │
│    ├─ Tool Execution: Ejecutar búsquedas              │
│    └─ Agent Loop: Iteración hasta respuesta           │
│    Status: 2 iteraciones completadas                   │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 7. OPENAI GPT-4o GENERATION                            │
│    ├─ Input: Query + Contexto (top 3 docs)            │
│    ├─ Processing: Generación de respuesta             │
│    ├─ Output: "Atiende de lunes a viernes 8-20h"      │
│    └─ Confidence: 0.95                                 │
│    Time: 0.25s                                         │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 8. VALIDACIÓN DE RESPUESTA (Seguridad)                 │
│    ├─ Output Sanitization: Verificar formato          │
│    ├─ Sensitive Data Filter: No expone información    │
│    ├─ Ethical Filter: No viola temas prohibidos       │
│    └─ Final Check: Respuesta segura                   │
│    Status: ✅ PASS                                      │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 9. REGISTRO EN AUDITORÍA (Trazabilidad)                │
│    ├─ Response recorded                                │
│    ├─ Decision logged: Confidence=0.95, Review=false  │
│    └─ Context saved: Documentos + sources             │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 10. CAPTURA DE MÉTRICAS (Observabilidad)               │
│    ├─ response_time: 0.45s total                      │
│    ├─ retrieval_time: 0.15s                           │
│    ├─ generation_time: 0.25s                          │
│    ├─ confidence_score: 0.95                          │
│    ├─ relevance: 9.0/10                               │
│    ├─ faithfulness: 9.2/10                            │
│    └─ success_rate: 98%                               │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 11. MÉTRICAS DE ESCALABILIDAD                          │
│    ├─ cpu_percent: 22%                                │
│    ├─ memory_mb: 285                                  │
│    ├─ memory_percent: 32%                             │
│    ├─ num_threads: 8                                  │
│    └─ system_health: HEALTHY                          │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 12. ACTUALIZAR HISTORIAL (Tab 2)                       │
│    ├─ Guardar en session_state                         │
│    ├─ Mostrar en Tab 2: Historial                      │
│    └─ Disponible para exportación                      │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 13. ACTUALIZAR DASHBOARD (Tab 7)                       │
│    ├─ Observabilidad: Nuevo registro                   │
│    ├─ Trazabilidad: Nuevo audit trail                  │
│    ├─ Seguridad: Contadores actualizados              │
│    └─ Escalabilidad: Nuevas métricas                   │
└────────────────────┬────────────────────────────────────┘
                     ↓
┌─────────────────────────────────────────────────────────┐
│ 14. RESPUESTA AL USUARIO (Tab 1)                       │
│    Output: "Atiende de lunes a viernes 8-20h"         │
│    Confianza: 0.95                                     │
│    Tiempo: 0.45s                                       │
│    Status: ✅ COMPLETO                                  │
└─────────────────────────────────────────────────────────┘
```

---

## 🔐 Componentes Principales

### 1. ObservabilityLogger (15+ Métricas)

```
Captura por consulta:
├── Tiempo de Respuesta
│   ├─ response_time: Total
│   ├─ retrieval_time: Búsqueda
│   └─ generation_time: Generación IA
├── Calidad
│   ├─ faithfulness: Fidelidad (0-10)
│   ├─ relevance: Relevancia (0-10)
│   └─ context_precision: Precisión (0-1)
├── Confiabilidad
│   ├─ confidence_score: Confianza (0-1)
│   ├─ success_rate: Éxito (%)
│   └─ review_rate: Necesita revisión (%)
├── Contexto
│   ├─ num_documents: Documentos usados
│   ├─ query_length: Largo de consulta
│   └─ user_id: Usuario
└── Almacenamiento
    ├─ DataFrame en sesión
    ├─ Visualización en Tab 3
    ├─ Dashboard en Tab 7
    └─ Exportable a JSON/CSV
```

### 2. TraceabilitySystem (Auditoría Completa)

```
Funcionalidad:
├── Trace IDs
│   ├─ UUID único por consulta
│   ├─ Timestamp ISO 8601
│   └─ Linkable a todas las métricas
├── Audit Trail
│   ├─ Query original + sanitizada
│   ├─ Documentos recuperados
│   ├─ Confianza de decisión
│   ├─ Status (accept/review/reject)
│   └─ Timestamp completo
├── Decision Logging
│   ├─ Respuesta generada
│   ├─ Confidence score
│   ├─ Fuentes utilizadas
│   └─ Motivo de revisión (si aplica)
└── Exportación
    ├─ JSON completo
    ├─ CSV de auditoría
    └─ Reportes de compliance
```

### 3. SecurityValidator (6 Capas)

```
Capa 1: Input Sanitization
├─ Máximo: 5000 caracteres
├─ Remove: null bytes, control chars
└─ Validación: UTF-8 encoding

Capa 2: Injection Detection
├─ Pattern Matching: SQL, Python, Shell
├─ Heuristics: Palabras clave sospechosas
└─ Score: 0-1 probabilidad

Capa 3: Rate Limiting
├─ Límite: 60 solicitudes/minuto
├─ Per User: Por ID
└─ Acción: Bloqueo automático

Capa 4: Sensitive Data Protection
├─ Credit Cards: Regex
├─ SSN: Regex
├─ Email: Regex
└─ Phone: Regex

Capa 5: Ethical Filtering
├─ Temas prohibidos
│  ├─ Violencia
│  ├─ Ilegalidad
│  ├─ Discriminación
│  └─ Contenido adulto
└─ Acción: Bloqueo de consulta

Capa 6: Output Validation
├─ Verificación de formato
├─ Sanitización de respuesta
├─ Detección de datos sensibles
└─ Longitud máxima: 10000 chars
```

### 4. PerformanceMonitor (Real-time)

```
Métricas en Tiempo Real:
├── CPU
│   ├─ cpu_percent: % utilización
│   └─ Histórico: Últimas 100 ops
├── Memory
│   ├─ memory_mb: MB en uso
│   ├─ memory_percent: % disponible
│   └─ Histórico: Últimas 100 ops
├── Threads
│   ├─ num_threads: Threads activos
│   └─ Process status: alive/zombie
└── Health Status
    ├─ HEALTHY: CPU<50%, Memory<400MB
    ├─ WARNING: CPU 50-80%, Memory 400-600MB
    └─ CRITICAL: CPU>80%, Memory>600MB
```

### 5. ScalabilityMetrics (Análisis)

```
Performance Analysis:
├── Response Time
│   ├─ P95: Percentil 95
│   ├─ P99: Percentil 99
│   ├─ Mean: Promedio
│   └─ Std Dev: Desviación
├── Throughput
│   ├─ Requests per minute
│   ├─ Success rate (%)
│   └─ Failed requests
├── Resource Efficiency
│   ├─ CPU per request
│   ├─ Memory per request
│   └─ Green computing score
└── Recommendations
    ├─ Optimization tips
    ├─ Bottleneck analysis
    └─ Scaling suggestions
```

---

## 🛡️ Flujo de Seguridad

```
REQUEST ENTERS SYSTEM
        ↓
        ├─→ [Sanitización] ─→ ¿Malformed?
        │                        │ SÍ → BLOCK + LOG
        │                        │ NO ↓
        │
        ├─→ [Rate Limiter] ─→ ¿Excede límite?
        │                          │ SÍ → BLOCK + LOG
        │                          │ NO ↓
        │
        ├─→ [Injection Detection] ─→ ¿Inyección?
        │                              │ SÍ → BLOCK + LOG
        │                              │ NO ↓
        │
        ├─→ [Sensitive Data] ─→ ¿Contiene PII?
        │                          │ SÍ → REDACT + WARN
        │                          │ NO ↓
        │
        ├─→ [Ethical Filter] ─→ ¿Tema prohibido?
        │                          │ SÍ → BLOCK + LOG
        │                          │ NO ↓
        │
        ├─→ [Process Query] ─→ Hybrid Search + Agent + GPT
        │
        ├─→ [Output Validation] ─→ ¿Output seguro?
        │                              │ NO → REJECT
        │                              │ SÍ ↓
        │
        ├─→ [Audit Trail] ─→ Record Decision + Trace ID
        │
        ├─→ [Logging] ─→ Capture 15+ Metrics
        │
        ├─→ [Performance] ─→ Record Resources
        │
        └─→ RESPONSE TO USER
             + Métricas en Tab 1
             + Historial en Tab 2
             + Dashboard en Tab 7
```

---

## 📚 Capas del Sistema

```
CAPA 1: PRESENTACIÓN (Streamlit)
├── 7 Tabs interactivos
├── CSS styling personalizado
├── Interfaz responsiva
└── Real-time updates

    ↓

CAPA 2: VALIDACIÓN Y SEGURIDAD
├── 6 capas de validación
├── Rate limiting
├── Sanitización
└── Ethical filtering

    ↓

CAPA 3: TRAZABILIDAD Y OBSERVABILIDAD
├── Trace IDs únicos
├── Audit trail
├── Decision logging
├── 15+ métricas

    ↓

CAPA 4: PROCESAMIENTO
├── Hybrid Search (BM25 + Vector)
├── LangChain Agent
├── OpenAI GPT-4o
└── Tool orchestration

    ↓

CAPA 5: MONITOREO Y ESCALABILIDAD
├── CPU/Memory monitoring
├── Performance metrics
├── Health status
└── Sustainability scoring

    ↓

CAPA 6: ALMACENAMIENTO
├── Session Memory
├── ChromaDB (embeddings)
├── Logs (audit trail)
└── Metrics cache

    ↓

CAPA 7: INTEGRACIÓN
├── .env configuration
├── API management
├── Session state
└── Error handling
```

---

## 📊 Matriz de Componentes

| Componente | Líneas | Función Principal |
|-----------|--------|----------|
| ObservabilityLogger | 80 | Logging de 15+ métricas |
| TraceabilitySystem | 90 | Trace IDs + Audit Trail |
| SecurityValidator | 120 | Validación 6 capas |
| EthicalFilter | 60 | Filtrado de temas |
| RateLimiter | 50 | Control de velocidad |
| PerformanceMonitor | 70 | Métricas del sistema |
| ScalabilityMetrics | 85 | Análisis de rendimiento |
| CSS Styling | 200+ | Diseño clínico |
| Core Logic | 900+ | Tabs + Processing |

**Total:** 1,700+ líneas de código

---

## 🚀 Características de Escalabilidad

```
HORIZONTAL SCALING
├── Load Balancer (future)
├── Multiple Workers
├── Stateless design
└── Database sharding

VERTICAL SCALING
├── Async processing
├── Streaming responses
├── Connection pooling
└── Query optimization

MONITORING & ALERTS
├── Real-time Alerts:
│   ├─ CPU > 80%
│   ├─ Memory > 600MB
│   └─ Response time > 2s
└── Metrics Export:
    ├─ Prometheus format
    ├─ JSON dumps
    └─ CSV reports
```

---

## 📝 Notas Técnicas

### ⚠️ IMPORTANTE: Versiones Exactas
- **LangChain 0.1.20:** API estable para agents
- **Streamlit 1.41.1:** Soporte session state
- **psutil 7.1.3:** Métricas cross-platform
- **Python 3.11.9:** Runtime recomendado

### Instalación Correcta
```bash
# SIEMPRE usar:
pip install -r requirements.txt

# NO mezclar:
pip install streamlit==1.41.1 langchain==0.1.20  # ❌ Incorrecto
pip install streamlit langchain                    # ❌ Incorrecto
```

### Verificación de Instalación
```bash
pip freeze
# Verificar que todas las versiones coincidan con requirements.txt
```

---

**Última actualización:** 24 de Noviembre, 2025  
**Versión:** 1.0  
**Estado:** ✅ Completo y Funcional
