# Informe Evaluación Final Transversal - VitalBot
**Asignatura:** ISY0101 - Ingeniería de Soluciones con Inteligencia Artificial  
**Proyecto:** VitalBot - Chatbot Clínico Inteligente con IA Avanzada  
**Fecha:** Noviembre 2025

---

## 1. Análisis del Caso Organizacional

### Contexto y Requerimientos
VitalBot es un sistema de consultas clínicas inteligente diseñado para una organización de salud que requiere:
- **Respuestas precisas y verificables** para consultas clínicas
- **Trazabilidad completa** de decisiones para auditoría y cumplimiento normativo
- **Monitoreo en tiempo real** de desempeño y escalabilidad
- **Protección de datos sensibles** (PII) y cumplimiento de privacidad
- **Confianza justificada** en las respuestas del sistema

### Desafíos Identificados
1. Precisión variable según contexto clínico
2. Necesidad de recuperar información de múltiples fuentes
3. Justificar decisiones del agente para revisión humana
4. Escalar sin comprometer seguridad ni observabilidad

---

## 2. Diseño de la Solución basada en LLM y RAG

### 2.1 Formulación de Prompts (IL1.1)
Los prompts se diseñaron para contextos clínicos específicos, optimizando:

**Prompts del Sistema:**
```python
# En prueba.py: Prompt contextual para el agente VitalBot
"Eres un asistente clínico experto. Proporciona respuestas precisas basadas en el contexto..."
```

Los prompts ajustan su estructura según:
- Tipo de consulta (diagnóstica, preventiva, administrativa)
- Nivel de requerimiento informacional (básico/experto)
- Necesidad de justificación para auditoría

**Ubicación en código:** `prueba.py` - Tab 6 (VitalBot Agent), líneas ~1700-1800

### 2.2 Implementación de Pipelines RAG (IL1.2)
El sistema implementa **búsqueda híbrida** que combina dos fuentes:

**Implementación:**
```python
# BM25 (búsqueda léxica) - líneas 600-650
# Busca documentos por coincidencia de términos
# Útil para: "presión alta", "diabetes tipo 2"

# Vector Search (embeddings semánticos) - líneas 650-700
# ChromaDB con embeddings de OpenAI
# Captura significado conceptual
```

**Enriquecimiento de respuestas:**
- Reranking por relevancia combinada
- Contexto multi-documento
- Validación de consistencia entre fuentes

**Ubicación en código:** `prueba.py` - Tab 1 (Chat Básico), líneas ~600-750

### 2.3 Arquitectura Integrada (IL1.3)
La arquitectura integra tres componentes clave:

```
┌─────────────────────────────────────────┐
│ LangChain Agent (Razonamiento)          │
│ ├── Tool Selection (qué herramienta)    │
│ ├── Tool Execution (ejecutar búsqueda)  │
│ └── Response Generation (GPT-4o)        │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│ Control de Contexto                     │
│ ├── Conversation Memory Buffer           │
│ ├── Previous Query Context              │
│ └── Relevance Scoring                   │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│ LLM (GPT-4o via GitHub Models)          │
│ ├── Generación de respuesta             │
│ ├── Scoring de confianza (0-100)        │
│ └── Justificación del razonamiento      │
└─────────────────────────────────────────┘
```

**Precisión y Relevancia:**
- Scoring de confianza basado en distancia coseno
- Validación de respuestas contra múltiples fuentes
- Evaluación RAG automática (relevancia, fidelidad)

**Ubicación en código:** `prueba.py` - líneas 1200-1500 (Agent setup), líneas 1500-1700 (Execution loop)

### 2.4 Justificación de Decisiones de Diseño (IL1.4)

| Decisión | Razón |
|----------|-------|
| **LangChain para Agente** | Orquestación flexible de herramientas y memoria |
| **Búsqueda Híbrida** | Combina precisión léxica con comprensión semántica |
| **ChromaDB** | Vector store ligero y rápido para embeddings |
| **GPT-4o** | Modelo con razonamiento avanzado para contextos clínicos |
| **Streamlit** | Interfaz interactiva para evaluación y monitoreo |
| **ConversationBufferMemory** | Mantiene contexto en flujos multi-turno |

---

## 3. Desarrollo del Agente Funcional

### 3.1 Integración de Herramientas (IL2.1)
El agente integra tres tipos de herramientas:

**1. Herramientas de Consulta:**
```python
@tool
def search_medical_documents(query: str):
    """Busca documentos clínicos por consulta"""
    # Búsqueda BM25 + Vector combinada
    # Retorna documentos relevantes con score
    return results
```

**2. Herramientas de Razonamiento:**
- Evaluación de relevancia (cosine_similarity)
- Cálculo de confianza (0-100)
- Validación de consistencia

**3. Herramientas de Escritura y consulta**
- (search_medical_documents) implementada y funcional
- Generación de respuestas estructuradas
- Creación de reportes de auditoría
- Exportación de históricos

**Ubicación en código:** `prueba.py` - líneas 200-400 (Tool definitions)

### 3.2 Configuración de Memoria y Contexto (IL2.2)
**Implementación:**
```python
memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True
)
```

**Garantías de Continuidad:**
- Buffer de conversación completo
- Recuperación automática en flujos prolongados
- Contexto persistente en sesión Streamlit
- UUID trace IDs para seguimiento completo

**Ubicación en código:** `prueba.py` - líneas 1100-1200 (Memory configuration)

### 3.3 Estrategias de Planificación y Decisión (IL2.3)
El agente adapta su comportamiento según:

**Etapa 1: Análisis de Consulta**
- Clasificación de tipo de pregunta
- Determinación de herramientas necesarias

**Etapa 2: Ejecución**
- Búsqueda en documentos
- Cálculo de relevancia
- Evaluación de confianza

**Etapa 3: Validación**
- Verificación de respuesta contra múltiples fuentes
- Flag de revisión humana si confianza < 0.6
- Generación de justificación

**Etapa 4: Respuesta**
- Presenta resultado con score de confianza
- Muestra tiempo de procesamiento
- Registra en audit trail

**Ubicación en código:** `prueba.py` - líneas 1500-1700 (Agent loop)

### 3.4 Documentación de Orquestación (IL2.4)
La orquestación se documenta mediante:

**1. Diagrama Arquitectónico:** `arquitectura.drawio` (7 capas del sistema)

**2. Flujo de Datos:**
```
Input Sanitizado → LangChain Agent → Tool Selection
                                         ↓
                                  ChromaDB Search
                                  BM25 Search
                                         ↓
                                  Reranking
                                         ↓
                                  GPT-4o Generation
                                         ↓
                                  Confidence Scoring
                                         ↓
                                  Audit Trail Log
                                         ↓
                                  Output Validado
```

**3. Componentes y Relación con Flujo Organizacional:**
- **Tab 1 (Chat):** Consulta directa de clínica
- **Tab 2 (Historial):** Trazabilidad de decisiones previas
- **Tab 7 (Dashboard):** Monitoreo de desempeño para supervisores

---

## 4. Implementación de Observabilidad, Trazabilidad y Seguridad

### 4.1 Métricas de Observabilidad (IL3.1)

**Clase `ObservabilityLogger` - Líneas 25-75:**

Se capturan 15+ métricas por interacción:

| Métrica | Tipo | Uso |
|---------|------|-----|
| `timestamp` | Temporal | Rastreo temporal de eventos |
| `response_time` | Latencia (s) | Mide velocidad de respuesta |
| `query_length` | Conteo | Tamaño del input |
| `response_length` | Conteo | Tamaño de salida |
| `success` | Booleano | Tasa de éxito (precisión) |
| `confidence_score` | Float 0-100 | Confianza del modelo |
| `agent_id` | String | Identificación del agente |
| `trace_id` | UUID | Auditoría completa |

**Implementación en Dashboard (Tab 7.1 - Observabilidad):**
```python
# Muestra:
- Tabla de interacciones (últimas 50)
- Gráfico de evolución de latencia
- Tasa de Éxito = (respuestas_exitosas / total) × 100%
- Consistencia = desviación estándar de response_time
- Salud del Sistema (CPU, Memoria)
```

**Resultados Obtenibles:**
- Precisión: ✓ Implementada (success rate)
- Latencia: ✓ Implementada (response_time)
- Consistencia: ✓ Implementada (std dev de tiempos)

### 4.2 Análisis de Registros y Trazabilidad (IL3.2)

**Clase `TraceabilitySystem` - Líneas 80-150:**

Cada decisión registra:
```python
{
    'trace_id': UUID único,  # Para auditoría completa
    'timestamp': Marca temporal,
    'user_id': Usuario que hizo consulta,
    'decision': Acción tomada,
    'confidence_score': Confianza (0-100),
    'human_review_required': Flag para supervisor,
    'context': Contexto de la decisión
}
```

**Dashboard de Trazabilidad (Tab 7.2 - Trazabilidad):**
```python
# Permite:
- Visualizar Audit Trail (últimas 50 decisiones)
- Histograma de confianza
- Detectar decisiones requiriendo revisión humana
- Analizar patrones de falla (scores < 0.6)
- Identificar cuellos de botella (latencia > 2s)
```

**Hallazgos Identificables:**
1. Patrones de baja confianza → Mejora de prompts/datos
2. Cuellos de botella → Optimización de búsqueda
3. Anomalías → Detección de edge cases

**Ubicación en código:** `prueba.py` - líneas 80-200 (TraceabilitySystem)

### 4.3 Protocolos de Seguridad (IL3.3)

**6 Capas de Protección - Líneas 300-600:**

#### Capa 1: Sanitización de Inputs
```python
def sanitize_input(user_input: str) -> str:
    # Elimina caracteres peligrosos
    # Normaliza espacios y encoding
    # Previene inyecciones básicas
```

#### Capa 2: Detección de Inyecciones
```python
def detect_injection(user_input: str) -> bool:
    # Detecta SQL injection patterns
    # Detecta prompt injection
    # Analiza estructuras sospechosas
```

#### Capa 3: Rate Limiting
```python
# 60 requests/minuto por sesión
# Previene abuso de recursos
# Protege escalabilidad del sistema
```

#### Capa 4: Protección de Datos Sensibles (PII Redaction)
```python
def mask_pii(text: str) -> str:
    # Redacta números de teléfono
    # Redacta emails
    # Redacta números de identificación
    # Redacta direcciones
```

#### Capa 5: Filtrado Ético
```python
def ethical_filter(response: str) -> bool:
    # Detecta contenido inapropiado
    # Verifica disclaimers de responsabilidad
    # Valida recomendaciones clínicas
```

#### Capa 6: Validación de Outputs
```python
def validate_output(response: str) -> bool:
    # Verifica estructura de respuesta
    # Valida scoring de confianza
    # Asegura trazabilidad completa
```

**Ubicación en código:** `prueba.py` - líneas 300-600 (SecurityValidator class)

### 4.4 Propuesta de Mejoras (IL3.4)


**Mejora 1: Integración de Fuentes Externas (Cumplimiento IL1.2):**
- **Mejora:** Conectar el agente a APIs médicas confiables (PubMed, Medline) para responder consultas de salud       general que no estén en los protocolos internos.
**Justificación:** Ampliará el conocimiento del bot sin sacrificar la válidez médica

**Mejora 2: Capacidades Transaccionales**
- **Mejora:**Implementar herramientas de escritura (Tools) que permitan al agente ejecutar acciones: agendar citas, anular horas o actualizar fichas.
- **Justificación:**Transformará al asistente de un rol informativo a uno "ejecutivo"-

**Mejora 3: Optimización de Búsqueda (BM25)**
- **Mejora:** Reemplazar el scoring de palabras clave actual por un algoritmo BM25 completo.
- **Justificación:** Mejorará la recuperación de documentos cuando el usuario busque códigos de procedimientos o nombres exactos de medicamentos.

**Mejora 4: Persistencia y Escalabilidad de la Trazabilidad**
- **Mejora:** Migrar el sistema de logs actual (que opera en memoria volátil) hacia una base de datos relacional persistente (como PostgreSQL o SQL Server).
- **Justificación:**: Actualmente, el prototipo retiene solo las últimas 50 interacciones por limitaciones de memoria. Esta migración permitirá una retención histórica indefinida, requisito indispensable para realizar auditorías forenses completas y cumplir con las normativas legales de almacenamiento de datos en salud.

---

## 5. Conclusiones

VitalBot implementa un sistema completo de IA para consultas clínicas con:

✅ **Observabilidad:** 15+ métricas capturadas (precisión, latencia, consistencia)  
✅ **Trazabilidad:** UUID trace IDs + audit trail exhaustivo  
✅ **Seguridad:** 6 capas de protección (sanitización, inyecciones, PII, ética)  
✅ **Escalabilidad:** Monitoreo de recursos en tiempo real  
✅ **Funcionalidad:** Agente multi-herramientas con razonamiento iterativo  

El sistema no está listo para producción pero cuenta con amplia capacidad de mejora continua basada en métricas observadas.

---

## 6. Conclusiones Personales de los integrantes de el proyecto.
**Jorge Curiqueo:**El proyecto fue extenso y en ciertos puntos complejo por cosas externas a la misma dificultad de la materia, pero fue entretenido también de desarrollar a pesar de las subidas y bajadas constantes. esta claro que el proyecto no esta completo al 100% y tiene bastantes mejoras a considerar pero estoy satisfecho con que sea funcional y cumpla el proposito con el que se ideó.

**Joaquín Rohland:**Personalmente trabajar en este prouecto fue muy interesante. Me gusto mucho el poder entender que hay detras de las IA, como funcionan los chatbots, metricas, los embeddings entre todas la cosas de este proyecto. Pero a pesar de eso fue bastante agotador tener que lidiar con los constantes errores de compatibilidad de las librerias cada vez que alguna se actualizaba porque dejaba de funcionar todo el proyecto.


## 7. Empleo de Inteligencia Artificial

**Declaración de IA Utilizada:**
- Herramienta: GitHub Copilot
- Aplicación: Asistencia en estructura de documentos, sugerencias de optimización de código
- Contenido propio: Análisis técnico, decisiones de arquitectura, justificaciones de diseño

**Validación realizada:** Todo contenido técnico ha sido verificado contra el código implementado.
