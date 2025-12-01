# 📝 GUÍA DE ANOTACIONES DEL CÓDIGO - VitalBot

Este documento explica todas las anotaciones agregadas al código para entender el funcionamiento completo.

---

## 🔍 SECCIONES ANOTADAS

### 1. **OBSERVABILIDAD** (Líneas 36-73)
**Archivo:** `prueba.py` - Clase `ObservabilityLogger`

**Qué hace:**
- Captura 15+ métricas por cada interacción del usuario
- Registra: timestamp, response_time, query_length, response_length, success, etc.

**Anotaciones agregadas:**
```python
# 📊 COMPONENTE: ObservabilityLogger
# Función: Captura 15+ métricas por cada interacción del usuario
# Métricas capturadas: timestamp, response_time, query_length, response_length, success, etc.
# Ubicación: Logs en st.session_state para auditoría y análisis posterior
```

**Métricas importantes:**
- `response_time`: Latencia (segundos) - MÉTRICA DE RENDIMIENTO
- `success`: Boolean (MÉTRICA DE PRECISIÓN)
- `trace_id`: UUID único para rastreo completo

---

### 2. **TRAZABILIDAD** (Líneas 76-110)
**Archivo:** `prueba.py` - Clase `TraceabilitySystem`

**Qué hace:**
- Crear pista de auditoría completa de TODAS las decisiones del agente
- Cumple con requisitos legales (GDPR, HIPAA) para sistemas clínicos

**Anotaciones agregadas:**
```python
# 🔎 COMPONENTE: TraceabilitySystem
# Función: Crear una pista de auditoría completa de todas las decisiones del agente
# Importante: Cumple con requisitos legales (GDPR, HIPAA) para sistemas clínicos
# Cada decisión tiene: trace_id, timestamp, contexto, confianza, flag de revisión humana
```

**Estructura de decisión:**
- `trace_id`: UUID para rastreo de extremo a extremo
- `confidence_score`: Confianza 0-1
- `human_review_required`: Flag automático si confianza < 0.7
- `reasoning`: Justificación de la decisión

---

### 3. **SEGURIDAD - 6 CAPAS** (Líneas 113-270)
**Archivo:** `prueba.py` - Clases `SecurityValidator`, `EthicalFilter`, `RateLimiter`

**Las 6 capas:**

#### CAPA 1: SANITIZACIÓN (línea 125)
```python
def sanitize_input(self, user_input):
    """Sanitizar entrada del usuario - CAPA 1 DE SEGURIDAD"""
    # Remover caracteres peligrosos: <, >, ", ', ;, &, |, `, $
    # Limitar longitud a 5000 caracteres (prevenir DoS)
```

#### CAPA 2: DETECCIÓN DE INYECCIONES (línea 135)
```python
def detect_prompt_injection(self, user_input):
    """Detectar intentos de prompt injection - CAPA 2 DE SEGURIDAD"""
    # Busca patrones: "ignore previous", "forget everything", "act as if", etc.
    # Contador de intentos bloqueados para monitoreo
```

#### CAPA 3: RATE LIMITING (línea 146)
```python
class RateLimiter:
    """Rate limiting para proteger contra abuso - CAPA 3 DE SEGURIDAD"""
    # Límite: 60 requests por minuto por usuario
    # Previene DoS (Denial of Service)
```

#### CAPAS 4-6: Implementadas en `SecurityValidator`
- CAPA 4: Protección de datos sensibles (PII Redaction)
- CAPA 5: Filtrado ético
- CAPA 6: Validación de outputs

---

### 4. **BÚSQUEDA HÍBRIDA** (Líneas 805-867)
**Archivo:** `prueba.py` - Función `hybrid_search_with_metrics()`

**Parámetros:**
```python
def hybrid_search_with_metrics(query, documents, embeddings, embeddings_model, client, top_k=5):
    # query: Pregunta del usuario
    # documents: Lista de documentos clínicos
    # embeddings: Matriz vectorial (search semántica)
    # embeddings_model: Modelo OpenAI
    # client: Cliente OpenAI
    # top_k: Documentos a recuperar (default 5)
```

**Flujo de búsqueda:**

1. **CAPA 1: SANITIZACIÓN** (línea 820)
   - Remover caracteres peligrosos

2. **CAPA 2: DETECCIÓN INYECCIONES** (línea 823)
   - Verificar intentos de manipulación

3. **AUDITORÍA: REGISTRAR INICIO** (línea 828)
   - Crear pista antes de procesar

4. **BÚSQUEDA SEMÁNTICA** (línea 840)
   - Embeddings OpenAI + cosine similarity
   - Resultado: scores [0.8, 0.6, 0.9, ...]

5. **BÚSQUEDA LÉXICA** (línea 849)
   - Coincidencia de palabras clave (BM25-like)
   - Complementa búsqueda semántica

6. **COMBINACIÓN HÍBRIDA** (línea 860)
   - 70% Semántica + 30% Léxica
   - Mejora recall

7. **RANKING TOP-K** (línea 863)
   - Ordenar y tomar mejores documentos

8. **MÉTRICAS** (línea 875)
   - Registrar latencia (MÉTRICA: rendimiento)

9. **AUDITORÍA FINAL** (línea 886)
   - Registrar que herramienta fue usada

---

### 5. **HERRAMIENTA DEL AGENTE** (Líneas 893-1171)
**Archivo:** `prueba.py` - Función `buscar_documentos_clinicos()`

**Qué es una herramienta:**
- Función que el agente puede invocar automáticamente
- El decorador `@tool` la registra como disponible
- El agente decide CUÁNDO usarla

**Anotaciones clave:**
```python
# ===== HERRAMIENTA DEL AGENTE 1: BÚSQUEDA DE DOCUMENTOS =====
# El agente llama esta función cuando pregunta sobre:
# - Protocolos médicos
# - Horarios de atención
# - Procedimientos
# - Información de la clínica
```

**Pasos internos:**
1. CAPA 3: RATE LIMITING (línea 906)
2. VALIDACIÓN: EMBEDDINGS DISPONIBLES (línea 914)
3. OBTENER DATOS DE SESIÓN (línea 922)
4. EJECUTAR BÚSQUEDA HÍBRIDA (línea 928)
5. MANEJAR RESULTADO VACÍO (línea 940)
6. FORMATEAR PARA AGENTE (línea 945)
7. AUDITORÍA: REGISTRAR USO (línea 950)
8. RETORNAR CONTEXTO (línea 960)

---

### 6. **INICIALIZACIÓN DEL AGENTE** (Líneas 1235-1316)
**Archivo:** `prueba.py` - Función `main()`

**PASO 3.1: CONFIGURAR CEREBRO**
```python
llm = ChatOpenAI(
    model="gpt-4o",  # Modelo de última generación
    temperature=0.7  # Balance: creatividad vs determinismo
)
```

**PASO 3.2: DEFINIR SISTEMA PROMPT**
- Identidad: "Eres VitalBot, asistente de Clínica VitalCare"
- Restricción: "Tu ÚNICA fuente = herramientas"
- Reglas: 4 reglas de comportamiento explícitas

**PASO 3.3: CREAR AGENTE**
- Combina: LLM (cerebro) + Herramientas + Prompt (instrucciones)

**PASO 3.4: INICIALIZAR MEMORIA**
- `ConversationBufferMemory`: Almacena TODOS los mensajes
- `st.session_state`: Persiste entre re-renders

**PASO 3.5: CREAR EJECUTOR**
```python
agent_executor = AgentExecutor(
    agent=agent,  # Agente creado
    tools=tools,  # Herramientas disponibles
    memory=memory,  # Memoria de conversación
    verbose=True,  # Debug info
    handle_parsing_errors=True  # Sin crashes
)
```

---

### 7. **CICLO DE CHAT** (Líneas 1758-1800)
**Archivo:** `prueba.py` - Tab 6 (Chatbot)

**PASO 1: ESCUCHAR INPUT DEL USUARIO**
```python
if user_input := st.chat_input("Escribe tu mensaje aquí..."):
```

**PASO 2: MOSTRAR EN UI**
```python
st.session_state.chat_display_messages.append({"role": "user", "content": user_input})
st.chat_message("user").write(user_input)
```

**PASO 3: INVOCAR AGENTE (¡LA MAGIA!)**
```python
response = agent_executor.invoke({
    "input": user_input,  # Pregunta
    "chat_history": st.session_state.agent_memory.chat_memory.messages  # Historial
})
```

**Aquí ocurre el loop del agente:**
1. Lee: Analiza `user_input`
2. Piensa: Decide si necesita herramientas
3. Actúa: Invoca `buscar_documentos_clinicos()` si aplica
4. Razona: Procesa documentos recuperados
5. Responde: Genera respuesta con GPT-4o

**PASO 4: EXTRAER Y MOSTRAR RESPUESTA**
```python
reply = response["output"]  # Extraer respuesta
st.chat_message("assistant").write(reply)  # Mostrar
```

---

## 📊 FLUJO COMPLETO DE UNA CONSULTA

```
Usuario escribe: "¿Cuáles son los horarios?"
        ↓
[ESCUCHAR] st.chat_input() captura entrada
        ↓
[MOSTRAR] Usuario ve su pregunta en chat
        ↓
[INVOCAR] agent_executor.invoke({input, chat_history})
        ↓
        ══════════ DENTRO DEL AGENTE ══════════
        ↓
[LEER] Analiza: "pregunta sobre horarios"
        ↓
[PENSAR] Decide: "necesito herramienta buscar_documentos_clinicos"
        ↓
[ACTUAR] Llama: buscar_documentos_clinicos("¿Cuáles son los horarios?")
        ↓
        ══════════ DENTRO DE LA HERRAMIENTA ══════════
        ↓
[AUDITAR] record_decision(trace_id, "search_initiated", confidence=1.0)
[SANITIZAR] sanitize_input("¿Cuáles son los horarios?")
[INYECCION] detect_prompt_injection() → False
[RATE-LIMIT] is_allowed("agent_user") → True (59/60 requests)
[OBTENER] documents, embeddings, embeddings_model de st.session_state
[BUSCAR] hybrid_search_with_metrics() 
    → BM25: encontrar "horarios" exacto
    → Embeddings: significado conceptual
    → Combinar: 70% semántica + 30% léxica
    → Resultado: [doc1 (score 0.95), doc2 (score 0.87), doc3 (score 0.76)]
[MÉTRICAS] log_metric("search_retrieval_time", 0.342s)
[AUDITAR] record_decision(trace_id, "tool_used", confidence=0.86)
[RETORNAR] "--- Contexto del Documento 1 ---\nLa clínica atiende..."
        ↓
        ══════════ FIN DE LA HERRAMIENTA ══════════
        ↓
[RAZONAR] Agente procesa contexto recuperado
        ↓
[GENERAR] GPT-4o genera respuesta basada en documentos
        ↓
[VALIDAR] validate_response() → OK
[ÉTICA] ethical_check() → OK
[AUDITAR] record_decision(trace_id, "response_generated", confidence=0.85)
[MÉTRICAS] log_interaction(trace_id, "vitalbot", user_input, response, 1.234s, success=True)
        ↓
        ══════════ FIN DEL AGENTE ══════════
        ↓
[RESPUESTA] Agent retorna: "La clínica atiende lunes a viernes..."
        ↓
[EXTRAER] reply = response["output"]
        ↓
[MOSTRAR] Usuario ve respuesta en chat
        ↓
[MEMORIA] ConversationBufferMemory actualizada automáticamente
```

---

## 🎯 PUNTOS CLAVE

### Observabilidad
- ✅ 15+ métricas capturadas
- ✅ UUID trace ID para seguimiento
- ✅ Dashboard de métricas en Tab 7.1

### Trazabilidad
- ✅ Audit trail exhaustivo
- ✅ Cada decisión registrada
- ✅ Flag automático para revisión humana si confianza < 0.7

### Seguridad
- ✅ 6 capas de protección
- ✅ Rate limiting: 60 req/min
- ✅ Sanitización + Detección inyecciones

### Agente
- ✅ Razonamiento iterativo
- ✅ Invocación automática de herramientas
- ✅ Memoria multi-turno
- ✅ Respuestas basadas en documentos ÚNICAMENTE

---

## 🔗 REFERENCIAS RÁPIDAS

| Componente | Línea | Función |
|---|---|---|
| ObservabilityLogger | 36 | Capturar métricas |
| TraceabilitySystem | 76 | Auditoría |
| SecurityValidator | 113 | Seguridad capa 1-2 |
| RateLimiter | 146 | Seguridad capa 3 |
| hybrid_search_with_metrics | 805 | Búsqueda híbrida |
| buscar_documentos_clinicos | 893 | Herramienta del agente |
| initialize del agente | 1235 | Configurar LLM + herramientas |
| Ciclo de chat | 1758 | Loop usuario → agente |

---

**Creado:** Noviembre 30, 2025  
**Proyecto:** VitalBot - Chatbot Clínico Inteligente  
**Asignatura:** ISY0101 - Ingeniería de Soluciones con IA
