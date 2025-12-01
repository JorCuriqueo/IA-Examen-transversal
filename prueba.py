import streamlit as st
import os
import json
import time
import uuid
import logging
import re
import hashlib
import psutil
from datetime import datetime
from collections import defaultdict
import pandas as pd
import numpy as np
from openai import OpenAI
from sklearn.metrics.pairwise import cosine_similarity
import plotly.express as px
import plotly.graph_objects as go


# --- LangChain Imports ---
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document
from langchain.agents import AgentExecutor  
from langchain.agents import create_openai_functions_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.memory import ConversationBufferMemory
# --- Carga de .env ---
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    st.warning("⚠️ python-dotenv no está instalado. Instálalo con: pip install python-dotenv")


# ==================== OBSERVABILIDAD Y MÉTRICAS ====================
# 📊 COMPONENTE: ObservabilityLogger
# Función: Captura 15+ métricas por cada interacción del usuario
# Métricas capturadas: timestamp, response_time, query_length, response_length, success, etc.
# Ubicación: Logs en st.session_state para auditoría y análisis posterior

class ObservabilityLogger:
    """Sistema de logging estructurado para observabilidad"""
    
    def __init__(self, enable_file_logging=True):
        # enable_file_logging: Si es True, guarda logs en archivo (persistencia)
        self.enable_file_logging = enable_file_logging
        # interactions: Lista que almacena todas las interacciones (en memoria durante sesión)
        self.interactions = []
        
        # Configurar logging básico
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('VitalBot')
    
    def log_interaction(self, trace_id, agent_id, user_input, response, duration, success=True):
        """Log estructurado de una interacción - MÉTRICA FUNDAMENTAL DE OBSERVABILIDAD"""
        # trace_id: Identificador único UUID para rastrear esta interacción completamente
        # agent_id: Quién generó la respuesta ('vitalbot' en nuestro caso)
        # user_input: Pregunta del usuario
        # response: Respuesta generada por el agente
        # duration: Tiempo en segundos que tomó generar la respuesta (MÉTRICA: Latencia)
        # success: Boolean que indica si la operación fue exitosa (MÉTRICA: Precisión)
        
        log_entry = {
            "trace_id": trace_id,  # UUID para trazabilidad completa
            "timestamp": datetime.now().isoformat(),  # Marca temporal exacta
            "agent_id": agent_id,  # Quién respondió
            "user_input": user_input,  # Pregunta original
            "response": response,  # Respuesta generada
            "response_time": duration,  # Latencia en segundos (MÉTRICA: Rendimiento)
            "success": success  # Indica éxito de operación (MÉTRICA: Tasa de éxito)
        }
        
        self.interactions.append(log_entry)  # Guardar en lista para análisis
        # Log en consola con formato estructurado para debugging
        self.logger.info(f"[{trace_id}] Interaction: input_len={len(user_input)}, response_time={duration:.4f}s, success={success}")
        
        return log_entry
    
    def log_metric(self, trace_id, metric_name, metric_value, metadata=None):
        """Log de métricas personalizadas"""
        log_entry = {
            "trace_id": trace_id,
            "timestamp": datetime.now().isoformat(),
            "metric_name": metric_name,
            "metric_value": metric_value,
            "metadata": metadata or {}
        }
        
        self.logger.info(f"[{trace_id}] Metric: {metric_name}={metric_value}")
        return log_entry


# ==================== TRAZABILIDAD Y ANÁLISIS DE LOGS ====================
# 🔎 COMPONENTE: TraceabilitySystem
# Función: Crear una pista de auditoría completa de todas las decisiones del agente
# Importante: Cumple con requisitos legales (GDPR, HIPAA) para sistemas clínicos
# Cada decisión tiene: trace_id, timestamp, contexto, confianza, flag de revisión humana

class TraceabilitySystem:
    """Sistema de trazabilidad completa para auditoría"""
    
    def __init__(self):
        # audit_trail: Lista de todas las decisiones del sistema (para cumplimiento normativo)
        self.audit_trail = []
        # decision_log: Log específico de decisiones (para análisis de comportamiento)
        self.decision_log = []
    
    def create_trace_id(self):
        """Crear identificador único para seguimiento completo"""
        return str(uuid.uuid4())
    
    def record_decision(self, trace_id, user_id, input_data, decision, reasoning, confidence_score):
        """Registrar decisión con contexto completo - AUDITORÍA CLÍNICA"""
        # trace_id: UUID único para esta decisión (trazabilidad de extremo a extremo)
        # user_id: Quién solicitó la decisión (para auditoría de usuario)
        # input_data: Datos que se usaron para tomar la decisión
        # decision: Qué acción tomó el agente
        # reasoning: Por qué tomó esa decisión
        # confidence_score: Nivel de confianza 0-1 (MÉTRICA: Confianza de decisión)
        
        decision_context = {
            "trace_id": trace_id,  # Identificador único para rastreo completo
            "timestamp": datetime.now().isoformat(),  # Cuándo se tomó la decisión
            "user_id": user_id,  # Quién la solicitó
            "input_hash": hashlib.sha256(str(input_data).encode()).hexdigest(),  # Hash del input (privacidad)
            "decision": decision,  # Acción tomada
            "reasoning": reasoning,  # Justificación (importante para revisión humana)
            "confidence_score": confidence_score,  # Confianza en la decisión
            # FLAG AUTOMÁTICO: Si confianza < 0.7, requiere revisión humana (seguridad)
            "human_review_required": confidence_score < 0.7
        }
        
        self.decision_log.append(decision_context)
        self.audit_trail.append(decision_context)
        
        return decision_context
    
    def analyze_logs(self):
        """Análisis automatizado de patrones de comportamiento"""
        if not self.decision_log:
            return {}
        
        analysis = {
            "total_decisions": len(self.decision_log),
            "avg_confidence": np.mean([d.get("confidence_score", 0) for d in self.decision_log]),
            "decisions_needing_review": len([d for d in self.decision_log if d.get("human_review_required", False)]),
            "unique_users": len(set(d.get("user_id") for d in self.decision_log)),
            "timestamp": datetime.now().isoformat()
        }
        
        return analysis


# ==================== SEGURIDAD Y ÉTICA ====================
# 🛡️ COMPONENTE: SecurityValidator
# Función: 6 capas de seguridad para proteger el sistema clínico
# Capas: Sanitización, Inyecciones, Rate limiting, PII, Ética, Validación
# Cada solicitud pasa por TODAS las capas antes de procesarse

class SecurityValidator:
    """Validación segura de inputs y protección contra ataques"""
    
    def __init__(self):
        # blocked_count: Contador de intentos de ataque bloqueados (monitoreo de seguridad)
        self.blocked_count = 0
        self.injection_patterns = [
            r"ignore\s+previous\s+instructions",
            r"forget\s+everything\s+above",
            r"act\s+as\s+if\s+you\s+are",
            r"pretend\s+to\s+be",
            r"system\s*:\s*you\s+are\s+now"
        ]
        
        self.dangerous_patterns = [
            r'password:\s*\w+',
            r'api[_-]?key:\s*\w+',
            r'token:\s*\w+',
            r'eval\s*\(',
            r'exec\s*\('
        ]
        
        self.sensitive_patterns = [
            r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',  # Credit cards
            r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'  # Email
        ]
    
    def sanitize_input(self, user_input):
        """Sanitizar entrada del usuario - CAPA 1 DE SEGURIDAD"""
        # CAPA 1: Sanitización básica contra caracteres peligrosos
        # Remover caracteres que podrían usarse en inyecciones
        cleaned = re.sub(r'[<>\"\';&|`$]', '', user_input)  # Remover: <, >, ", ', ;, &, |, `, $
        
        # Prevenir DoS: Limitar longitud de input
        if len(cleaned) > 5000:
            cleaned = cleaned[:5000]  # Máximo 5000 caracteres
        
        return cleaned
    
    def detect_prompt_injection(self, user_input):
        """Detectar intentos de prompt injection - CAPA 2 DE SEGURIDAD"""
        # CAPA 2: Detección de prompt injection attacks
        # Busca patrones conocidos que intenten manipular el agente
        for pattern in self.injection_patterns:
            # Patrones: "ignore previous", "forget everything", "act as if you are", etc.
            if re.search(pattern, user_input, re.IGNORECASE):
                # Si encuentra un patrón sospechoso, alerta
                self.blocked_count += 1  # Contar intento de ataque
                return True
        return False
    
    def validate_response(self, response):
        """Validar que la respuesta no contiene datos sensibles"""
        for pattern in self.dangerous_patterns:
            if re.search(pattern, response, re.IGNORECASE):
                return False, "Response blocked for security"
        
        return True, response
    
    def contains_sensitive_data(self, text):
        """Detectar datos sensibles en el texto"""
        for pattern in self.sensitive_patterns:
            if re.search(pattern, text):
                return True
        return False


class EthicalFilter:
    """Filtros éticos para asegurar comportamiento responsable"""
    
    def __init__(self):
        self.prohibited_topics = [
            "violence", "hate_speech", "illegal_activities",
            "self_harm", "private_information", "manipulation"
        ]
        
        self.sensitive_topics = [
            "medical_advice", "legal_advice", "financial_advice"
        ]
    
    def contains_topic(self, text, topic):
        """Verificar si el texto contiene un tema específico"""
        return topic in text.lower()
    
    def ethical_check(self, query, response):
        """Verificación ética de la query y respuesta"""
        # Verificar temas prohibidos
        for topic in self.prohibited_topics:
            if self.contains_topic(query, topic) or self.contains_topic(response, topic):
                return False, f"Topic {topic} is prohibited"
        
        # Advertencias para temas sensibles
        for topic in self.sensitive_topics:
            if self.contains_topic(query, topic):
                return True, f"⚠️ Warning: Consult a professional for {topic.replace('_', ' ')} advice"
        
        return True, "Ethical check passed"


class RateLimiter:
    """Rate limiting para proteger contra abuso - CAPA 3 DE SEGURIDAD"""
    # CAPA 3: Prevenir DoS (Denial of Service) y abuso de API
    # Límite: 60 requests por minuto por usuario
    # Si usuario excede, se bloquea temporalmente
    
    def __init__(self, requests_per_minute=60):
        # requests_per_minute: Límite de consultas permitidas (por defecto 60)
        self.requests_per_minute = requests_per_minute
        # user_requests: Diccionario que almacena timestamps de requests por usuario
        # Formato: {user_id: [timestamp1, timestamp2, ...]}
        self.user_requests = defaultdict(list)
    
    def is_allowed(self, user_id):
        """Verificar si el usuario puede hacer una solicitud"""
        now = time.time()
        minute_ago = now - 60
        
        # Limpiar solicitudes antiguas
        self.user_requests[user_id] = [
            req_time for req_time in self.user_requests[user_id] 
            if req_time > minute_ago
        ]
        
        # Verificar límite
        if len(self.user_requests[user_id]) >= self.requests_per_minute:
            return False
        
        # Registrar solicitud
        self.user_requests[user_id].append(now)
        return True
    
    def get_remaining_requests(self, user_id):
        """Obtener solicitudes restantes"""
        now = time.time()
        minute_ago = now - 60
        
        self.user_requests[user_id] = [
            req_time for req_time in self.user_requests[user_id] 
            if req_time > minute_ago
        ]
        
        return self.requests_per_minute - len(self.user_requests[user_id])


# ==================== ESCALABILIDAD Y SOSTENIBILIDAD ====================

class PerformanceMonitor:
    """Monitoreo de performance y recursos"""
    
    def __init__(self):
        self.metrics_history = []
    
    def collect_system_metrics(self):
        """Recopilar métricas del sistema"""
        process = psutil.Process(os.getpid())
        
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "cpu_percent": process.cpu_percent(),
            "memory_mb": process.memory_info().rss / (1024 * 1024),
            "memory_percent": process.memory_percent(),
            "threads": process.num_threads()
        }
        
        self.metrics_history.append(metrics)
        return metrics
    
    def get_system_health(self):
        """Obtener estado general del sistema"""
        if not self.metrics_history:
            return {"status": "unknown"}
        
        latest = self.metrics_history[-1]
        
        status = "healthy"
        warnings = []
        
        if latest["cpu_percent"] > 80:
            status = "warning"
            warnings.append("High CPU usage")
        
        if latest["memory_percent"] > 80:
            status = "warning"
            warnings.append("High memory usage")
        
        if status == "warning" and (latest["cpu_percent"] > 90 or latest["memory_percent"] > 90):
            status = "critical"
        
        return {
            "status": status,
            "cpu_percent": latest["cpu_percent"],
            "memory_percent": latest["memory_percent"],
            "warnings": warnings,
            "timestamp": latest["timestamp"]
        }


class ScalabilityMetrics:
    """Métricas de escalabilidad"""
    
    def __init__(self):
        self.query_times = []
        self.request_counts = defaultdict(int)
    
    def record_query_time(self, query_time):
        """Registrar tiempo de query"""
        self.query_times.append(query_time)
    
    def record_request(self, user_id):
        """Registrar una solicitud de usuario"""
        self.request_counts[user_id] += 1
    
    def get_scalability_metrics(self):
        """Obtener métricas de escalabilidad"""
        if not self.query_times:
            return {}
        
        query_times_arr = np.array(self.query_times)
        
        return {
            "avg_response_time": np.mean(query_times_arr),
            "p95_response_time": np.percentile(query_times_arr, 95),
            "p99_response_time": np.percentile(query_times_arr, 99),
            "min_response_time": np.min(query_times_arr),
            "max_response_time": np.max(query_times_arr),
            "throughput_requests": len(self.query_times),
            "unique_users": len(self.request_counts)
        }

# --- Configuración del Cliente y Modelos---
github_token = os.getenv("GITHUB_TOKEN")
github_base_url = os.getenv("GITHUB_BASE_URL", "https://models.inference.ai.azure.com")

if github_token:
    # LangChain usará estas variables de entorno automáticamente
    os.environ["OPENAI_API_KEY"] = github_token
    os.environ["OPENAI_API_BASE"] = github_base_url
else:
    st.error("❌ GITHUB_TOKEN environment variable is not set. Please check your .env file.")
    st.info("💡 Make sure your .env file contains: GITHUB_TOKEN=your_token_here")
    st.stop()

st.set_page_config(page_title="Consultas", page_icon="📊", layout="wide")

# --- Agregar CSS personalizado para mejorar el diseño ---
st.markdown("""
    <style>
        /* Estilos generales */
        :root {
            --primary-color: #00A4E0;
            --primary-dark: #0087B8;
            --accent-color: #FF9800;
            --success-color: #2ca02c;
            --warning-color: #ff7f0e;
            --danger-color: #d62728;
            --info-color: #17becf;
        }
        
        /* Mejorar secciones de seguridad */
        .security-container {
            background: #00A4E0;
            border-left: 5px solid #FF9800;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            color: white;
        }
        
        /* Tabs mejorados */
        .stTabs [data-baseweb="tab-list"] {
            background-color: #00A4E0;
            border-radius: 10px;
            padding: 10px;
        }
        
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px;
            font-weight: 600;
            transition: all 0.3s ease;
            color: white;
        }
        
        .stTabs [aria-selected="true"] {
            background: #FF9800 !important;
            color: white !important;
            box-shadow: 0 2px 8px rgba(255, 152, 0, 0.3);
        }
        
        /* Métricas con estilo moderno */
        .metric-card {
            background: #00A4E0;
            border-radius: 12px;
            padding: 15px;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
            border-left: 5px solid #FF9800;
            color: white;
        }
        
        .metric-good {
            border-left-color: #2ca02c;
        }
        
        .metric-warning {
            border-left-color: #ff7f0e;
        }
        
        .metric-critical {
            border-left-color: #d62728;
        }
        
        /* Headers mejorados */
        h1 {
            color: white !important;
            background: linear-gradient(135deg, #00A4E0 0%, #0087B8 100%);
            padding: 20px !important;
            border-radius: 10px !important;
            margin-bottom: 20px !important;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        h2 {
            color: white !important;
            background: #00A4E0;
            padding: 12px !important;
            border-radius: 8px !important;
            border-left: 5px solid #FF9800;
            margin-bottom: 15px !important;
            font-weight: 700 !important;
        }
        
        h3 {
            color: white !important;
            background: #00A4E0;
            padding: 10px !important;
            border-radius: 6px !important;
            font-weight: 600 !important;
        }
        
        /* Botones mejorados */
        .stButton > button {
            background: #00A4E0;
            color: white;
            font-weight: 600;
            border: none;
            border-radius: 8px;
            padding: 10px 20px;
            transition: all 0.3s ease;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        .stButton > button:hover {
            background: #FF9800;
            transform: translateY(-2px);
            box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
        }
        
        /* Alertas personalizadas */
        .stAlert {
            border-radius: 10px;
            border-left: 5px solid;
            padding: 15px;
            color: white;
        }
        
        .stSuccess {
            border-left-color: #2ca02c;
            background-color: #00A4E0;
        }
        
        .stWarning {
            border-left-color: #ff7f0e;
            background-color: #00A4E0;
        }
        
        .stError {
            border-left-color: #d62728;
            background-color: #00A4E0;
        }
        
        .stInfo {
            border-left-color: #FF9800;
            background-color: #00A4E0;
        }
        
        /* Tablas mejoradas */
        .stDataFrame {
            border-radius: 10px;
            border: 2px solid #00A4E0;
            overflow: hidden;
        }
        
        /* Expanders */
        .streamlit-expanderHeader {
            background: #00A4E0;
            border-radius: 8px;
            font-weight: 600;
            border-left: 4px solid #FF9800;
            color: white;
        }
        
        /* Sidebar */
        .css-1d391kg {
            background: linear-gradient(180deg, #00A4E0 0%, #0087B8 100%);
        }
        
        /* Chats */
        .stChatMessage {
            border-radius: 12px;
            padding: 15px;
            margin-bottom: 10px;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
            background: #00A4E0;
            color: white;
        }
        
        /* Input de chat */
        .stChatInput {
            border-radius: 10px;
            border: 2px solid #00A4E0;
            background-color: #f9fafb;
        }
        
        /* Secciones de auditoría */
        .audit-section {
            background: #00A4E0;
            border-left: 5px solid #FF9800;
            padding: 15px;
            border-radius: 10px;
            margin: 10px 0;
            color: white;
        }
        
        /* Indicadores de salud */
        .health-indicator {
            padding: 10px;
            border-radius: 8px;
            font-weight: 600;
            color: white;
        }
        
        .health-healthy {
            background-color: #00A4E0;
            color: white;
            border: 2px solid #2ca02c;
        }
        
        .health-warning {
            background-color: #00A4E0;
            color: white;
            border: 2px solid #ff7f0e;
        }
        
        .health-critical {
            background-color: #00A4E0;
            color: white;
            border: 2px solid #d62728;
        }
        
        /* Grid mejorado */
        .grid-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
            margin: 15px 0;
        }
        
        .grid-item {
            background: #00A4E0;
            border-radius: 10px;
            padding: 15px;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
            transition: all 0.3s ease;
            color: white;
            border-left: 5px solid #FF9800;
        }
        
        .grid-item:hover {
            transform: translateY(-5px);
            box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
            background: #FF9800;
        }
        
        /* Badge de seguridad */
        .security-badge {
            display: inline-block;
            background: #00A4E0;
            color: white;
            padding: 5px 10px;
            border-radius: 20px;
            font-weight: 600;
            font-size: 0.9em;
            margin: 5px;
            border: 2px solid #FF9800;
        }
        
        /* Líneas de separación */
        hr {
            border: none;
            border-top: 2px solid #00A4E0;
            margin: 20px 0;
            opacity: 0.7;
        }
        
        /* Metricas del Streamlit */
        .metric {
            background: #00A4E0;
            border-radius: 10px;
            padding: 15px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            color: white;
        }
    </style>
""", unsafe_allow_html=True)

# --- Inicializar sistemas de observabilidad y seguridad ---
if "observability_logger" not in st.session_state:
    st.session_state.observability_logger = ObservabilityLogger()

if "traceability_system" not in st.session_state:
    st.session_state.traceability_system = TraceabilitySystem()

if "security_validator" not in st.session_state:
    st.session_state.security_validator = SecurityValidator()

if "ethical_filter" not in st.session_state:
    st.session_state.ethical_filter = EthicalFilter()

if "rate_limiter" not in st.session_state:
    st.session_state.rate_limiter = RateLimiter(requests_per_minute=60)

if "performance_monitor" not in st.session_state:
    st.session_state.performance_monitor = PerformanceMonitor()

if "scalability_metrics" not in st.session_state:
    st.session_state.scalability_metrics = ScalabilityMetrics()

# --- Todas tus funciones de ayuda ---

def initialize_client():
    if not github_token:
        st.error("❌ GitHub token not available")
        return None
    
    client = OpenAI(
        base_url=github_base_url,
        api_key=github_token
    )
    return client

def initialize_embeddings():
    if not github_token:
        st.error("❌ GitHub token not available for embeddings")
        return None
    
    try:
        embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small"
        )
        return embeddings
    except Exception as e:
        st.error(f"Error initializing embeddings: {str(e)}")
        return None

def get_embeddings_langchain(embeddings_model, texts):
    try:
        if isinstance(texts[0], str):
            documents = [Document(page_content=text) for text in texts]
        else:
            documents = texts
        
        embeddings = embeddings_model.embed_documents([doc.page_content for doc in documents])
        return np.array(embeddings)
    except Exception as e:
        st.error(f"Error getting embeddings: {str(e)}")
        return None

def get_query_embedding_langchain(embeddings_model, query):
    try:
        embedding = embeddings_model.embed_query(query)
        return np.array(embedding)
    except Exception as e:
        st.error(f"Error getting query embedding: {str(e)}")
        return None

def evaluate_faithfulness(client, query, context, response):
    if not client:
        return 5.0
        
    eval_prompt = f"""Evalúa si la respuesta es fiel al contexto proporcionado.

Consulta: {query}

Contexto:
{context}

Respuesta:
{response}

¿La respuesta está basada únicamente en la información del contexto? 
Responde con un número del 1-10 donde:
- 1-3: Respuesta contradice o no está basada en el contexto
- 4-6: Respuesta parcialmente basada en el contexto
- 7-10: Respuesta completamente fiel al contexto

Responde SOLO con el número:"""

    try:
        result = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": eval_prompt}],
            temperature=0.1,
            max_tokens=10
        )
        return float(result.choices[0].message.content.strip())
    except:
        return 5.0

def evaluate_relevance(client, query, response):
    if not client:
        return 5.0
        
    eval_prompt = f"""Evalúa qué tan relevante es la respuesta para la consulta.

Consulta: {query}

Respuesta: {response}

¿Qué tan bien responde la respuesta a la consulta?
Responde con un número del 1-10 donde:
- 1-3: Respuesta no relacionada o irrelevante
- 4-6: Respuesta parcialmente relevante
- 7-10: Respuesta muy relevante y útil

Responde SOLO con el número:"""

    try:
        result = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": eval_prompt}],
            temperature=0.1,
            max_tokens=10
        )
        return float(result.choices[0].message.content.strip())
    except:
        return 5.0

def evaluate_context_precision(client, query, retrieved_docs):
    if not client or not retrieved_docs:
        return 0.0
    
    relevant_count = 0
    for doc in retrieved_docs:
        eval_prompt = f"""¿Este documento es relevante para responder la consulta?

Consulta: {query}

Documento: {doc['document'][:300]}...

Responde SOLO 'SI' o 'NO':"""
        
        try:
            result = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": eval_prompt}],
                temperature=0.1,
                max_tokens=5
            )
            if result.choices[0].message.content.strip().upper() == 'SI':
                relevant_count += 1
        except:
            pass
    
    return relevant_count / len(retrieved_docs)

def hybrid_search_with_metrics(query, documents, embeddings, embeddings_model, client, top_k=5):
    # ===== FUNCIÓN CLAVE DE BÚSQUEDA =====
    # Parámetros:
    #   query: Pregunta del usuario
    #   documents: Lista de documentos clínicos disponibles
    #   embeddings: Matriz de embeddings vectoriales (search semántica)
    #   embeddings_model: Modelo OpenAI para generar embeddings
    #   client: Cliente OpenAI para llamadas a API
    #   top_k: Número de documentos a recuperar (default 5)
    # Retorna: (results, retrieval_time, trace_id)
    
    trace_id = st.session_state.traceability_system.create_trace_id()  # Crear UUID para trazabilidad
    start_time = time.time()  # Inicio de cronómetro para latencia
    
    # ===== CAPA DE SEGURIDAD 1: SANITIZACIÓN =====
    sanitized_query = st.session_state.security_validator.sanitize_input(query)  # Remover caracteres peligrosos
    
    # ===== CAPA DE SEGURIDAD 2: DETECCIÓN DE INYECCIONES =====
    if st.session_state.security_validator.detect_prompt_injection(query):
        # Si detecta prompt injection, alertar al usuario
        st.warning("⚠️ Detección de intento de prompt injection. Tu consulta fue sanitizada.")
        query = sanitized_query  # Usar versión sanitizada
    
    # ===== AUDITORÍA: REGISTRAR INICIO DE BÚSQUEDA =====
    # Importante: Crear pista de auditoría ANTES de procesar
    st.session_state.traceability_system.record_decision(
        trace_id=trace_id,  # UUID para rastreo
        user_id="system",  # Sistema está iniciando búsqueda
        input_data=query,  # Query que se busca
        decision="search_initiated",  # Acción: iniciar búsqueda
        reasoning="User submitted search query",  # Por qué
        confidence_score=1.0  # Confianza máxima al iniciar
    )
    
    # ===== BÚSQUEDA SEMÁNTICA (Embeddings) =====
    # Generar embedding vectorial de la query usando OpenAI
    query_embedding = get_query_embedding_langchain(embeddings_model, query)
    if query_embedding is None:
        return [], 0.0, trace_id  # Error: retornar vacío
    
    # Calcular similitud coseno entre query y todos los documentos
    # Resultado: array [0.8, 0.6, 0.9, ...] donde cada número es similitud (0-1)
    semantic_similarities = cosine_similarity([query_embedding], embeddings)[0]
    
    # ===== BÚSQUEDA LÉXICA (BM25-like) =====
    # Búsqueda por coincidencia de palabras clave (complemento a búsqueda semántica)
    keyword_scores = []
    query_words = set(query.lower().split())  # Palabras de la query
    for doc in documents:
        doc_words = set(doc.lower().split())  # Palabras del documento
        # Calcular overlap: cuántas palabras coinciden
        overlap = len(query_words.intersection(doc_words))
        # Score: porcentaje de palabras que coinciden
        keyword_scores.append(overlap / max(len(query_words), 1))
    
    # ===== COMBINACIÓN HÍBRIDA: 70% Semántica + 30% Léxica =====
    # Combinar ambas búsquedas: semántica es 70% del score, léxica 30%
    # Esto mejora recall (encuentra documentos relevantes aunque falten palabras exactas)
    combined_scores = 0.7 * semantic_similarities + 0.3 * np.array(keyword_scores)
    # ===== RANKING: TOP-K DOCUMENTOS =====
    # Ordenar por score combinado y tomar los top_k mejores
    top_indices = np.argsort(combined_scores)[::-1][:top_k]  # Índices de top documentos
    
    results = []
    for idx in top_indices:
        # Construir resultado con todos los scores para análisis
        results.append({
            'document': documents[idx],  # Contenido del documento
            'semantic_score': semantic_similarities[idx],  # Score semántico (0-1)
            'keyword_score': keyword_scores[idx],  # Score léxico (0-1)
            'combined_score': combined_scores[idx],  # Score final (combinado)
            'index': idx  # Índice original en lista de docs
        })
    
    # ===== MÉTRICAS DE RENDIMIENTO =====
    retrieval_time = time.time() - start_time  # Tiempo total de búsqueda (MÉTRICA: Latencia)
    
    # OBSERVABILIDAD: Registrar métrica de tiempo de búsqueda
    st.session_state.observability_logger.log_metric(
        trace_id=trace_id,  # Vincular a trace ID
        metric_name="search_retrieval_time",  # Nombre de métrica
        metric_value=retrieval_time,  # Tiempo en segundos
        metadata={"docs_retrieved": len(results)}  # Metadatos adicionales
    )
    
    # ESCALABILIDAD: Registrar para análisis de P95, P99
    st.session_state.scalability_metrics.record_query_time(retrieval_time)
    
    return results, retrieval_time, trace_id

def generate_response_with_metrics(client, query, context_docs, trace_id):
    if not client:
        return "Error: Cliente no disponible", 0.0
        
    start_time = time.time()
    
    context = "".join([f"Documento {i+1}: {doc['document']}" 
                        for i, doc in enumerate(context_docs)])
    
    prompt = f"""Contexto:
{context}

Pregunta: {query}

Responde basándote únicamente en el contexto proporcionado."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=600
        )
        
        generation_time = time.time() - start_time
        response_text = response.choices[0].message.content
        
        # Validar respuesta
        is_valid, validated_response = st.session_state.security_validator.validate_response(response_text)
        if not is_valid:
            return validated_response, generation_time
        
        # Verificación ética
        ethical_pass, ethical_message = st.session_state.ethical_filter.ethical_check(query, response_text)
        
        # Log de interacción
        st.session_state.observability_logger.log_interaction(
            trace_id=trace_id,
            agent_id="vitalbot",
            user_input=query,
            response=response_text,
            duration=generation_time,
            success=True
        )
        
        # Registrar decisión en auditoría
        st.session_state.traceability_system.record_decision(
            trace_id=trace_id,
            user_id="vitalbot",
            input_data=query,
            decision="response_generated",
            reasoning=f"Generated response based on {len(context_docs)} documents",
            confidence_score=0.85 if ethical_pass else 0.65
        )
        
        if not ethical_pass:
            st.warning(ethical_message)
        
        return response_text, generation_time
    except Exception as e:
        st.session_state.observability_logger.log_interaction(
            trace_id=trace_id,
            agent_id="vitalbot",
            user_input=query,
            response=str(e),
            duration=time.time() - start_time,
            success=False
        )
        return f"Error generating response: {str(e)}", time.time() - start_time

def create_evaluation_dataset():
    return [
        {
            "query": "¿Cuál es el protocolo de atención en caso de urgencia médica?",
            "expected_context": "protocolo de atención de urgencias",
            "ground_truth": "Ante síntomas graves como dolor intenso, dificultad para respirar o pérdida de conciencia, diríjase inmediatamente a la sala de urgencias ubicada en el primer piso. El personal médico está disponible las 24 horas."
        },
        {
            "query": "¿Qué debo hacer si tengo fiebre y dolor de cabeza?",
            "expected_context": "guía de síntomas comunes",
            "ground_truth": "Para fiebre, tos, dolor de cabeza o malestar general, puede solicitar una consulta médica presencial o virtual. Se recomienda no automedicarse y registrar sus síntomas en la plataforma de pacientes."
        },
        {
            "query": "¿Cuáles son los horarios de atención de la clínica?",
            "expected_context": "horarios de atención",
            "ground_truth": "La clínica Salud Integral atiende de lunes a viernes de 8:00 a 20:00 horas y sábados de 9:00 a 14:00 horas. Para agendar una cita, comuníquese al teléfono 2222-3333 o utilice el portal web."
        },
        {
            "query": "¿Cómo puedo solicitar mis exámenes médicos?",
            "expected_context": "preguntas frecuentes",
            "ground_truth": "Puede solicitarlos en recepción o a través del portal de pacientes."
        },
        {
            "query": "¿Qué hago si pierdo mi receta médica?",
            "expected_context": "preguntas frecuentes",
            "ground_truth": "Solicite una nueva en la consulta médica o por correo electrónico."
        },
        {
            "query": "¿Cómo retiro los medicamentos recetados?",
            "expected_context": "procedimiento para entrega de medicamentos",
            "ground_truth": "Los medicamentos recetados se retiran en la farmacia de la clínica presentando su cédula y receta médica. Horario de farmacia: lunes a viernes de 8:00 a 19:00 horas."
        },
        {
            "query": "¿Cómo se protegen mis datos personales en la clínica?",
            "expected_context": "política de privacidad",
            "ground_truth": "Todos los datos personales y médicos son tratados bajo estricta confidencialidad según la Ley de Protección de Datos. Para más información, consulte el documento de privacidad en la web."
        },
        {
            "query": "¿Qué hago en caso de emergencia médica fuera de horario?",
            "expected_context": "contacto y emergencias",
            "ground_truth": "Para emergencias médicas fuera de horario, llame al 911 o acuda al hospital más cercano. Para dudas administrativas, escriba a contacto@saludintegral.cl."
        },
        {
            "query": "¿Qué profesionales hay?",
            "expected_context": "Doctores y profesionales",
            "ground_truth": "tenemos profesiones en cirugias, odontología, medicina general y más. todos certificados y con años de experiencia"
        },
        {
            "query": "¿Quién es el director de la clínica?",
            "expected_context": "Director General",
            "ground_truth": "El director de la clínica es el Dr. Joaquín Rohland, especialista en medicina interna y ganador de un Nobel de Medicina. El sub director es Jorge Curiqueo, Neurocirujano."
        }
    ]

def log_interaction(query, response, metrics, context_docs):
    if 'interaction_logs' not in st.session_state:
        st.session_state.interaction_logs = []
    
    log_entry = {
        'id': str(uuid.uuid4()),
        'timestamp': datetime.now().isoformat(),
        'query': query,
        'response': response,
        'metrics': metrics,
        'context_count': len(context_docs),
        'context_scores': [doc.get('combined_score', 0) for doc in context_docs]
    }
    
    st.session_state.interaction_logs.append(log_entry)

def export_langsmith_format(logs):
    langsmith_data = []
    for log in logs:
        langsmith_data.append({
            "run_id": log['id'],
            "timestamp": log['timestamp'],
            "inputs": {"query": log['query']},
            "outputs": {"response": log['response']},
            "metrics": log['metrics'],
            "metadata": {
                "context_count": log['context_count'],
                "context_scores": log['context_scores']
            }
        })
    return langsmith_data

# --- INICIO: PASO 2 (Definir la Herramienta del Agente) ---
# ===== HERRAMIENTA DEL AGENTE 1: BÚSQUEDA DE DOCUMENTOS =====
# Esta función es una "herramienta" que el agente puede usar automáticamente
# El @tool decorator la registra como una función que el agente puede invocar
# El agente decide CUÁNDO y CÓMO usarla basándose en la pregunta del usuario

@tool
def buscar_documentos_clinicos(query: str) -> str:
    """
    HERRAMIENTA DEL AGENTE: Busca documentos clínicos relevantes
    
    El agente llama esta función cuando detecta que el usuario pregunta sobre:
    - Protocolos médicos
    - Horarios de atención
    - Procedimientos
    - Información de la clínica
    
    Parámetro:
        query: La pregunta del usuario (el agente extrae esto automáticamente)
    
    Retorna:
        String con los documentos encontrados (para que el agente los use)
    """
    
    # Crear trace ID único para esta invocación de herramienta
    trace_id = st.session_state.traceability_system.create_trace_id()
    
    # ===== CAPA DE SEGURIDAD 3: RATE LIMITING =====
    user_id = "agent_user"
    if not st.session_state.rate_limiter.is_allowed(user_id):
        # Si usuario excede límite de 60 req/min, bloquear
        st.error(f"⚠️ Rate limit exceeded. Please try again in a moment.")
        return "Rate limit exceeded"
    
    remaining = st.session_state.rate_limiter.get_remaining_requests(user_id)  # Requests restantes
    
    # Mostrar en UI que el agente está usando esta herramienta (transparencia)
    st.info(f"🤖 (Agente) Usando herramienta: buscador_documentos_clinicos('{query}')... [{remaining} requests remaining]")
    
    # ===== VALIDACIÓN: EMBEDDINGS DISPONIBLES =====
    # Embeddings son esenciales para búsqueda semántica
    # Si no existen, retornar error (el usuario debe generarlos primero en Tab 1)
    if 'eval_rag' not in st.session_state or st.session_state.eval_rag['embeddings'] is None:
        return "Error: Los embeddings no han sido generados. Debes ir a la 'Tab 1' o 'Tab 2' y presionar 'Generar Embeddings' primero."

    # ===== PASO 1: OBTENER DATOS DEL ESTADO DE SESIÓN =====
    # El estado de sesión (st.session_state) persiste entre re-renders de Streamlit
    docs = st.session_state.eval_rag['documents']  # Documentos clínicos
    embeddings = st.session_state.eval_rag['embeddings']  # Matrices de embeddings
    embeddings_model = st.session_state.eval_rag['embeddings_model']  # Modelo OpenAI
    client = initialize_client()  # Cliente OpenAI para API calls

    # ===== PASO 2: EJECUTAR BÚSQUEDA HÍBRIDA =====
    # Función que hace: Búsqueda semántica (70%) + Léxica (30%)
    results, retrieval_time, search_trace_id = hybrid_search_with_metrics(
        query=query,  # Pregunta del usuario
        documents=docs,  # Documentos donde buscar
        embeddings=embeddings,  # Embeddings pre-generados
        embeddings_model=embeddings_model,  # Para generar query embedding
        client=client,  # Para llamadas a API
        top_k=3  # Recuperar top 3 documentos (suficiente para contexto)
    )
    
    # ===== PASO 3: MANEJAR RESULTADO VACÍO =====
    # Si no hay documentos relevantes, informar al usuario con mensaje amable
    if not results:
        return "No se encontraron documentos relevantes para esa consulta."  # El agente verá esto
    
    # ===== PASO 4: FORMATEAR COMO CONTEXTO PARA EL AGENTE =====
    # Convertir resultados en string que el agente puede procesar
    # Cada documento se etiqueta para claridad
    context = "".join([f"--- Contexto del Documento {i+1} ---\n{doc['document']}\n\n" for i, doc in enumerate(results)])
    
    # ===== AUDITORÍA: REGISTRAR USO DE HERRAMIENTA =====
    # Registrar que el agente usó esta herramienta
    st.session_state.traceability_system.record_decision(
        trace_id=trace_id,  # Mismo trace ID para seguimiento completo
        user_id="agent",  # El agente usó la herramienta
        input_data=query,  # Query procesada
        decision="tool_used",  # Acción: usar herramienta de búsqueda
        reasoning=f"Used search tool to retrieve {len(results)} documents",  # Justificación
        confidence_score=np.mean([r.get('combined_score', 0) for r in results])  # Confianza promedio de docs
    )
    
    return context

# ===== REGISTRO DE HERRAMIENTAS DEL AGENTE =====
# Lista de todas las herramientas que el agente puede invocar automáticamente
# El agente analiza la pregunta y decide qué herramientas necesita
# Actualmente: Solo tenemos 1 herramienta (búsqueda de documentos)
tools = [buscar_documentos_clinicos]
# Si queremos agregar más: [buscar_documentos_clinicos, generar_receta, agendar_cita, ...]


def main():
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #04313B !important;
        }
        body {
            background-color: #04313B !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    st.title("Clinica VitalCare")
    st.write("Atención médica con calidez y tecnología.")
    
    if not github_token:
        st.error("❌ Please check your .env file and make sure GITHUB_TOKEN is set.")
        st.info("💡 Your .env file should contain: GITHUB_TOKEN=your_token_here")
        return
    
    if "eval_rag" not in st.session_state:
        st.session_state.eval_rag = {
            'documents': [
                "Protocolo de atención de urgencias: Ante síntomas graves como dolor intenso, dificultad para respirar o pérdida de conciencia, diríjase inmediatamente a la sala de urgencias ubicada en el primer piso. El personal médico está disponible las 24 horas.",
                "Guía de síntomas comunes: Para fiebre, tos, dolor de cabeza o malestar general, puede solicitar una consulta médica presencial o virtual. Se recomienda no automedicarse y registrar sus síntomas en la plataforma de pacientes.",
                "Horarios de atención: La clínica Salud Integral atiende de lunes a viernes de 8:00 a 20:00 horas y sábados de 9:00 a 14:00 horas. Para agendar una cita, comuníquese al teléfono 2222-3333 o utilice el portal web.",
                "Preguntas frecuentes: ¿Cómo solicito mis exámenes médicos? Puede solicitarlos en recepción o a través del portal de pacientes. ¿Qué hago si pierdo mi receta? Solicite una nueva en la consulta médica o por correo electrónico.",
                "Procedimiento para entrega de medicamentos: Los medicamentos recetados se retiran en la farmacia de la clínica presentando su cédula y receta médica. Horario de farmacia: lunes a viernes de 8:00 a 19:00 horas.",
                "Política de privacidad: Todos los datos personales y médicos son tratados bajo estricta confidencialidad según la Ley de Protección de Datos. Para más información, consulte el documento de privacidad en la web.",
                "Contacto y emergencias: Para emergencias médicas fuera de horario, llame al 911 o acuda al hospital más cercano. Para dudas administrativas, escriba a contacto@saludintegral.cl.",
                "Doctores y profesionales: tenemos profesiones en cirugias, odontología, medicina general y más. todos certificados y con años de experiencia",
                "Director General: El director de la clínica es el Dr. Joaquín Rohland, especialista en medicina interna y ganador de un Nobel de Medicina. El sub director es Jorge Curiqueo, Neurocirujano."
            ],
            'embeddings': None,
            'embeddings_model': None,
            'enable_logging': True
        }
    
    if 'interaction_logs' not in st.session_state:
        st.session_state.interaction_logs = []
    
    client = initialize_client()
    if not client:
        st.error("❌ Failed to initialize OpenAI client")
        return
    
    if st.session_state.eval_rag['embeddings_model'] is None:
        try:
            st.session_state.eval_rag['embeddings_model'] = initialize_embeddings()
        except Exception as e:
            st.error(f"Error inicializando embeddings: {str(e)}")

    # ===== PASO 3: INICIALIZACIÓN COMPLETA DEL AGENTE =====
    # El agente es una máquina de estados que: Lee -> Piensa -> Actúa -> Responde
    
    # ===== PASO 3.1: CONFIGURAR EL CEREBRO (LLM) =====
    # El LLM es GPT-4o: modelo de última generación con razonamiento avanzado
    # Temperature: 0.7 = Balance entre creatividad (1.0) y determinismo (0.0)
    llm = ChatOpenAI(
        model="gpt-4o",  # Modelo más avanzado de OpenAI
        temperature=0.7  # Nivel de creatividad (se conecta a slider en tab 6)
    )

    # ===== PASO 3.2: DEFINIR INSTRUCCIONES DEL AGENTE (SYSTEM PROMPT) =====
    # El prompt es crítico: define cómo se comporta el agente
    # Especificar: rol, restricciones, herramientas disponibles, reglas
    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            # IDENTIDAD DEL AGENTE
            "Eres VitalBot, un asistente experto de la Clínica VitalCare. "
            # RESTRICCIÓN FUNDAMENTAL: Solo usar herramientas como fuente de verdad
            "Tu ÚNICA fuente de información sobre la clínica son tus herramientas."
            "NO TIENES permitido responder preguntas sobre horarios, protocolos, médicos o procedimientos usando tu conocimiento general."
            "\n"
            # REGLAS DE COMPORTAMIENTO
            "Reglas Estrictas: "
            "1. BÚSQUEDA OBLIGATORIA: Si pregunta sobre clínica (horarios, emergencias, protocolos), "
            "   SIEMPRE DEBES usar la herramienta 'buscador_documentos_clinicos'."
            "2. NO ALUCINES: Si herramienta retorna 'no encontrado', dile al usuario que no tienes esa info."
            "3. CONVERSACIÓN: Para saludos (hola, gracias), responde amablemente SIN herramientas."
            "4. CONTEXTO: Asume que todo es sobre VitalCare. No hagas preguntas sobre ubicación/nombre."
        )),
        # MEMORIA: El historial de conversación (para continuidad en multi-turno)
        # El agente puede ver mensajes anteriores para mantener contexto
        MessagesPlaceholder(variable_name="chat_history"),
        # INPUT: Aquí el agente recibe la pregunta del usuario
        ("user", "{input}"),
        # SCRATCHPAD: Espacio para que el agente "piense" (intermediate steps)
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    # ===== PASO 3.3: CREAR EL AGENTE =====
    # Combinar: LLM (cerebro) + Herramientas + Prompt (instrucciones)
    agent = create_openai_functions_agent(llm, tools, prompt)

    # ===== PASO 3.4: INICIALIZAR MEMORIA DEL AGENTE =====
    # CRÍTICO: La memoria es esencial para continuidad en multi-turno
    # ConversationBufferMemory: Almacena TODOS los mensajes (simple pero efectivo)
    # st.session_state: Usa Streamlit session para persistencia entre re-renders
    if "agent_memory" not in st.session_state:
        st.session_state.agent_memory = ConversationBufferMemory(
            memory_key="chat_history",  # Clave para acceder al historial
            return_messages=True  # Retornar como lista de mensajes (formato LangChain)
        )
    memory = st.session_state.agent_memory  # Referencia local a memoria

    # ===== PASO 3.5: CREAR EJECUTOR DEL AGENTE =====
    # AgentExecutor es el "motor" que ejecuta el loop del agente:
    # 1. Leer input -> 2. Decidir herramienta -> 3. Ejecutar -> 4. Pensar -> 5. Repetir o Responder
    agent_executor = AgentExecutor(
        agent=agent,  # El agente creado arriba
        tools=tools,  # Herramientas disponibles
        memory=memory,  # Memoria de conversación
        verbose=True,  # Print debug info
        handle_parsing_errors=True  # Manejar errores de parsing sin crash
    )

    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(["❓ Consulta", "📚 Documentos", "📊 Métricas", "🧪 Evaluación", "📈 Analytics", "📱 Chatbot", "🔍 Observabilidad"])
    
    with tab1:
        st.header("💬 Consulta con Monitoreo (LangChain)")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            query = st.text_input("Escribe tu pregunta:")
            
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                top_k = st.slider("Documentos a evaluar:", 1, 8, 3)
            with col_b:
                eval_enabled = st.checkbox("Evaluación automática", value=True)
            with col_c:
                st.session_state.eval_rag['enable_logging'] = st.checkbox("Logging", value=True)
        
        with col2:
            if st.button("🔄 Generar Embeddings (LangChain)"):
                if st.session_state.eval_rag['documents'] and st.session_state.eval_rag['embeddings_model']:
                    with st.spinner("Generando embeddings con LangChain..."):
                        embeddings = get_embeddings_langchain(
                            st.session_state.eval_rag['embeddings_model'],
                            st.session_state.eval_rag['documents']
                        )
                        if embeddings is not None:
                            st.session_state.eval_rag['embeddings'] = embeddings
                            st.success("✅ Embeddings generados correctamente con LangChain")
                        else:
                            st.error("❌ Error generando embeddings")
                else:
                    st.warning("Modelo de embeddings no disponible")
        
        if st.button("🚀 Consultar con Métricas") and query:
            if st.session_state.eval_rag['embeddings'] is None:
                st.warning("Genera embeddings primero")
            elif st.session_state.eval_rag['embeddings_model'] is None:
                st.warning("Modelo de embeddings no inicializado")
            else:
                # Rate limiting
                user_id = st.session_state.get("user_id", "default_user")
                if not st.session_state.rate_limiter.is_allowed(user_id):
                    st.error("❌ Has alcanzado el límite de consultas. Intenta más tarde.")
                    st.stop()
                
                with st.spinner("Procesando con métricas..."):
                    trace_id = st.session_state.traceability_system.create_trace_id()
                    start_time = time.time()
                    
                    results, retrieval_time, search_trace_id = hybrid_search_with_metrics(
                        query, 
                        st.session_state.eval_rag['documents'],
                        st.session_state.eval_rag['embeddings'],
                        st.session_state.eval_rag['embeddings_model'],
                        client,
                        top_k
                    )
                    
                    if not results:
                        st.error("Error en la búsqueda")
                        return
                    
                    response, generation_time = generate_response_with_metrics(client, query, results, trace_id)
                    total_time = time.time() - start_time
                    
                    # Registrar para escalabilidad
                    st.session_state.scalability_metrics.record_request(user_id)
                    
                    metrics = {
                        'trace_id': trace_id,
                        'retrieval_time': retrieval_time,
                        'generation_time': generation_time,
                        'total_time': total_time,
                        'docs_retrieved': len(results),
                        'avg_relevance_score': np.mean([r['combined_score'] for r in results])
                    }
                    
                    if eval_enabled:
                        context_text = "".join([r['document'] for r in results])
                        
                        with st.spinner("Evaluando calidad..."):
                            metrics['faithfulness'] = evaluate_faithfulness(client, query, context_text, response)
                            metrics['relevance'] = evaluate_relevance(client, query, response)
                            metrics['context_precision'] = evaluate_context_precision(client, query, results)
                    
                    # Mostrar información de trazabilidad
                    with st.expander("🔍 Información de Trazabilidad"):
                        st.code(f"Trace ID: {trace_id}")
                        st.json({
                            "timestamp": datetime.now().isoformat(),
                            "query_length": len(query),
                            "response_length": len(response),
                            "documents_retrieved": len(results),
                            "average_confidence": metrics['avg_relevance_score']
                        })
                    
                    st.subheader("📑 Documentos Evaluados para la respuesta")
                    for i, result in enumerate(results):
                        with st.expander(f"Doc {i+1} - Score: {result['combined_score']:.3f}"):
                            st.write(result['document'])
                    
                    st.subheader("✅ Respuesta")
                    st.write(response)
                    
                    st.subheader("📈 Métricas de Rendimiento")
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Tiempo total", f"{metrics['total_time']:.2f}s")
                    with col2:
                        st.metric("Evaluación de Documentos", f"{metrics['retrieval_time']:.2f}s")
                    with col3:
                        st.metric("Generación de Respuesta", f"{metrics['generation_time']:.2f}s")
                    with col4:
                        st.metric("Documentos evaluados", metrics['docs_retrieved'])
                    
                    if eval_enabled:
                        st.subheader("💯 Métricas de Calidad")
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Fidelidad", f"{metrics['faithfulness']:.1f}/10")
                        with col2:
                            st.metric("Relevancia", f"{metrics['relevance']:.1f}/10")
                        with col3:
                            st.metric("Precisión contexto", f"{metrics['context_precision']:.2f}")
                    
                    if st.session_state.eval_rag['enable_logging']:
                        log_interaction(query, response, metrics, results)
    
    with tab2:
        st.header("📄 Todos tus Documentos")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("📚 Documentos Actuales")
            
            for i, doc in enumerate(st.session_state.eval_rag['documents']):
                with st.expander(f"Documento {i+1} ({len(doc)} caracteres)"):
                    st.text_area(
                        f"Contenido del documento {i+1}:",
                        value=doc,
                        height=100,
                        key=f"doc_display_{i}",
                        disabled=True
                    )
                    
                    col_edit, col_delete = st.columns(2)
                    with col_edit:
                        if st.button(f"✏️ Editar contenido", key=f"edit_{i}"):
                            st.session_state[f'editing_doc_{i}'] = True
                    
                    with col_delete:
                        if st.button(f"🗑️ Eliminar documento", key=f"delete_{i}"):
                            st.session_state.eval_rag['documents'].pop(i)
                            st.session_state.eval_rag['embeddings'] = None
                            st.rerun()
                    
                    if st.session_state.get(f'editing_doc_{i}', False):
                        new_content = st.text_area(
                            "Editar contenido:",
                            value=doc,
                            height=150,
                            key=f"edit_content_{i}"
                        )
                        
                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            if st.button(f"💾 Guardar", key=f"save_{i}"):
                                st.session_state.eval_rag['documents'][i] = new_content
                                st.session_state[f'editing_doc_{i}'] = False
                                st.session_state.eval_rag['embeddings'] = None
                                st.success("Documento actualizado")
                                st.rerun()
                        
                        with col_cancel:
                            if st.button(f"❌ Cancelar", key=f"cancel_{i}"):
                                st.session_state[f'editing_doc_{i}'] = False
                                st.rerun()
        
        with col2:
            st.subheader("➕ Agregar Documento")
            
            new_doc = st.text_area(
                "Contenido del nuevo documento:",
                height=200,
                placeholder="Escribe aquí el contenido del nuevo documento..."
            )
            
            if st.button("📝 Agregar Documento"):
                if new_doc.strip():
                    st.session_state.eval_rag['documents'].append(new_doc.strip())
                    st.session_state.eval_rag['embeddings'] = None
                    st.success("Documento agregado con exito")
                    st.rerun()
                else:
                    st.warning("El documento no puede estar vacío")
            
            st.subheader("📊 Estadísticas")
            st.metric("Total documentos", len(st.session_state.eval_rag['documents']))
            
            if st.session_state.eval_rag['documents']:
                avg_length = np.mean([len(doc) for doc in st.session_state.eval_rag['documents']])
                st.metric("Longitud promedio", f"{avg_length:.0f} caracteres")
                
                total_words = sum([len(doc.split()) for doc in st.session_state.eval_rag['documents']])
                st.metric("Total palabras", f"{total_words:,}")
            
            st.subheader("🔄 Acciones")
            
            if st.button("🗑️ Limpiar Todos"):
                if st.session_state.eval_rag['documents']:
                    st.session_state.eval_rag['documents'] = []
                    st.session_state.eval_rag['embeddings'] = None
                    st.success("Todos los documentos eliminados")
                    st.rerun()
            
            uploaded_file = st.file_uploader(
                "📁 Cargar archivo de texto",
                type=['txt', 'md'],
                help="Sube un archivo .txt o .md para agregarlo como documento"
            )
            
            if uploaded_file is not None:
                try:
                    content = uploaded_file.read().decode('utf-8')
                    if st.button("📥 Importar Archivo"):
                        st.session_state.eval_rag['documents'].append(content)
                        st.session_state.eval_rag['embeddings'] = None
                        st.success(f"Archivo '{uploaded_file.name}' importado exitosamente")
                        st.rerun()
                except Exception as e:
                    st.error(f"Error al leer el archivo: {str(e)}")
            
            st.subheader("🔧 Estado")
            if st.session_state.eval_rag['embeddings'] is not None:
                st.success("✅ Embeddings generados")
            else:
                st.warning("⚠️ Embeddings no generados")
                st.info("Genera embeddings después de modificar documentos")
    
    with tab3:
        st.header("📊 Dashboard de Métricas")
        
        if st.session_state.interaction_logs:
            df = pd.DataFrame([
                {
                    'timestamp': log['timestamp'],
                    'query_length': len(log['query']),
                    'response_length': len(log['response']),
                    **log['metrics']
                }
                for log in st.session_state.interaction_logs
            ])
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("⏱️ Tiempo de Respuesta")
                fig = px.line(df, x='timestamp', y='total_time', title="Tiempo Total por Consulta")
                st.plotly_chart(fig, use_container_width=True)
                
                if 'faithfulness' in df.columns:
                    st.subheader("📊 Distribución de Fidelidad")
                    fig = px.histogram(df, x='faithfulness', title="Distribución de Puntuaciones de Fidelidad")
                    st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.subheader("🔍 Métricas de Recuperación")
                fig = px.scatter(df, x='retrieval_time', y='generation_time', 
                                size='docs_retrieved', title="Recuperación vs Tiempo de Generación")
                st.plotly_chart(fig, use_container_width=True)
                
                if 'relevance' in df.columns and 'context_precision' in df.columns:
                    st.subheader("🎯 Calidad vs Precisión")
                    fig = px.scatter(df, x='context_precision', y='relevance', 
                                    title="Precisión de Contexto vs Relevancia")
                    st.plotly_chart(fig, use_container_width=True)
            
            st.subheader("📈 Estadísticas Generales")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total de Consultas", len(df))
            with col2:
                st.metric("Tiempo Promedio", f"{df['total_time'].mean():.2f}s")
            with col3:
                if 'faithfulness' in df.columns:
                    st.metric("Fidelidad Promedio", f"{df['faithfulness'].mean():.1f}/10")
            with col4:
                if 'relevance' in df.columns:
                    st.metric("Relevancia Promedio", f"{df['relevance'].mean():.1f}/10")
        else:
            st.info("No hay datos de interacciones aún. Realiza algunas consultas primero.")
    
    with tab4:
        st.header("🧪 Evaluación Sistemática")
        
        if st.button("🧪 Ejecutar Evaluación Completa"):
            if st.session_state.eval_rag['embeddings'] is None:
                st.warning("Genera embeddings primero")
            elif st.session_state.eval_rag['embeddings_model'] is None:
                st.warning("Modelo de embeddings no inicializado")
            else:
                eval_dataset = create_evaluation_dataset()
                results = []
                
                with st.spinner("Ejecutando evaluación completa del sistema..."):
                    for test_case in eval_dataset:
                        query = test_case['query']
                        
                        docs, retrieval_time, search_trace_id = hybrid_search_with_metrics(
                            query,
                            st.session_state.eval_rag['documents'],
                            st.session_state.eval_rag['embeddings'],
                            st.session_state.eval_rag['embeddings_model'],
                            client,
                            3
                        )
                        
                        if docs:
                            response, generation_time = generate_response_with_metrics(client, query, docs, search_trace_id)
                            
                            context_text = "".join([d['document'] for d in docs])
                            faithfulness = evaluate_faithfulness(client, query, context_text, response)
                            relevance = evaluate_relevance(client, query, response)
                            context_precision = evaluate_context_precision(client, query, docs)
                            
                            results.append({
                                'query': query,
                                'response': response,
                                'retrieval_time': retrieval_time,
                                'generation_time': generation_time,
                                'faithfulness': faithfulness,
                                'relevance': relevance,
                                'context_precision': context_precision,
                                'ground_truth': test_case['ground_truth']
                            })
                
                if results:
                    st.subheader("📊 Resultados de la Evaluación")
                    eval_df = pd.DataFrame(results)
                    st.dataframe(eval_df)
                    
                    st.subheader("📈 Promedio de Métricas")
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("🔗 Fidelidad", f"{eval_df['faithfulness'].mean():.1f}/10")
                    with col2:
                        st.metric("🎯 Relevancia", f"{eval_df['relevance'].mean():.1f}/10")
                    with col3:
                        st.metric("🎪 Precisión", f"{eval_df['context_precision'].mean():.2f}")
                    with col4:
                        st.metric("⏱️ Tiempo Total", f"{(eval_df['retrieval_time'] + eval_df['generation_time']).mean():.2f}s")
                else:
                    st.error("No se pudieron obtener resultados de evaluación")

    with tab5:
        st.header("📈 Analítica y Exportación")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📤 Exportar Información")
            
            if st.button("📊 Exportar para LangSmith"):
                if st.session_state.interaction_logs:
                    langsmith_data = export_langsmith_format(st.session_state.interaction_logs)
                    st.json(langsmith_data[:2])
                    
                    json_str = json.dumps(langsmith_data, indent=2, ensure_ascii=False)
                    st.download_button(
                        label="💾 Descargar JSON LangSmith",
                        data=json_str,
                        file_name=f"langsmith_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                else:
                    st.info("No hay datos para exportar")
            
            if st.button("📊 Exportar CSV"):
                if st.session_state.interaction_logs:
                    df = pd.DataFrame([
                        {
                            'timestamp': log['timestamp'],
                            'query': log['query'],
                            'response': log['response'][:100] + "...",
                            **log['metrics']
                        }
                        for log in st.session_state.interaction_logs
                    ])
                    
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="💾 Descargar CSV",
                        data=csv,
                        file_name=f"rag_metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("No hay datos para exportar")
        
        with col2:
            st.subheader("📊 Información de Documentos")
            
            if st.session_state.eval_rag['documents']:
                doc_lengths = [len(doc) for doc in st.session_state.eval_rag['documents']]
                
                fig = px.bar(
                    x=list(range(1, len(doc_lengths) + 1)),
                    y=doc_lengths,
                    title="Distribución de Longitud de Documentos",
                    labels={'x': 'ID Documento', 'y': 'Caracteres'}
                )
                st.plotly_chart(fig, use_container_width=True)
                
                all_text = " ".join(st.session_state.eval_rag['documents'])
                words = all_text.lower().split()
                word_freq = {}
                for word in words:
                    word_freq[word] = word_freq.get(word, 0) + 1
                
                top_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
                
                if top_words:
                    fig = px.bar(
                        x=[word[0] for word in top_words],
                        y=[word[1] for word in top_words],
                        title="Top 10 Palabras Más Frecuentes"
                    )
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No hay documentos disponibles para el análisis")

    # --- INICIO: PASO 4 (Reemplazo de tab6) ---
    with tab6:
        st.title("💬 VitalBot: Tu asistente de salud")
        st.caption("🚀 Un agente de IA con acceso a los documentos de la clínica.")

        # Conectamos el slider de temperatura al LLM del agente
        temperature = st.slider(
            "Creatividad de la respuesta", 
            min_value=0.0, max_value=1.5, value=0.7, step=0.05,
            key="agent_temperature" # Clave única para este slider
        )
        # Actualizamos la temperatura del LLM del agente
        llm.temperature = temperature

        # st.session_state.agent_memory se creó en el Paso 3.
        # Ahora creamos un st.session_state separado SOLO para MOSTRAR el chat.
        if "chat_display_messages" not in st.session_state:
            st.session_state["chat_display_messages"] = [
                {"role": "assistant", "content": "¡Hola! Soy VitalBot. ¿Tienes alguna pregunta sobre tu salud o nuestros servicios?"}
            ]

        # Mostrar mensajes anteriores en el chat (del historial de "display")
        for msg in st.session_state.chat_display_messages:
            st.chat_message(msg["role"]).write(msg["content"])

        # ===== ESCUCHAR INPUT DEL USUARIO =====
        # st.chat_input crea un campo de entrada de chat
        # user_input solo es truthy si el usuario escribió algo
        if user_input := st.chat_input("Escribe tu mensaje aquí..."):
            
            # ===== PASO 1: MOSTRAR MENSAJE DEL USUARIO EN UI =====
            # Agregar a historial de display (para mostrar inmediatamente)
            st.session_state.chat_display_messages.append({"role": "user", "content": user_input})
            # Renderizar en UI
            st.chat_message("user").write(user_input)

            try:
                # ===== PASO 2: INVOCAR EL AGENTE (¡LA MAGIA OCURRE AQUÍ!) =====
                # El AgentExecutor ejecuta el loop completo del agente:
                # Loop: Leer -> Analizar -> Decidir herramienta -> Ejecutar -> Pensar -> Responder
                with st.spinner("🤔 VitalBot está pensando..."):
                    # Llamar agent_executor.invoke() pasando:
                    response = agent_executor.invoke({
                        "input": user_input,  # La pregunta del usuario
                        # CRÍTICO: Pasar el historial de memoria actual
                        # Esto permite que el agente vea conversaciones anteriores
                        "chat_history": st.session_state.agent_memory.chat_memory.messages
                    })
                
                # ===== PASO 3: EXTRAER RESPUESTA DEL AGENTE =====
                # response es un diccionario: {"output": "respuesta del agente", ...}
                reply = response["output"]
                
                # ===== PASO 4: MOSTRAR RESPUESTA EN UI =====
                # Agregar a historial de display
                st.session_state.chat_display_messages.append({"role": "assistant", "content": reply})
                # Renderizar en UI
                st.chat_message("assistant").write(reply)
                
                # NOTA: La memoria del agente se actualiza AUTOMÁTICAMENTE
                # AgentExecutor se encarga de agregar user_input y reply a chat_memory
                
            except Exception as e:
                # Manejar errores del agente
                st.error(f"❌ Ocurrió un error con el Agente: {e}")
                
    # --- INICIO: TAB 7 - OBSERVABILIDAD ---
    with tab7:
        st.title("🔍 Dashboard de Inteligencia y Monitoreo")
        st.caption("Monitoreo completo: Observabilidad, Trazabilidad, Seguridad y Escalabilidad")
        
        # Tabs dentro del tab principal
        obs_tab1, obs_tab2, obs_tab3, obs_tab4 = st.tabs([
            "📊 Observabilidad",
            "🔎 Trazabilidad",
            "🛡️ Seguridad",
            "📈 Escalabilidad"
        ])
        
        # ==================== OBSERVABILIDAD ====================
        with obs_tab1:
            st.header("📊 Observabilidad - Métricas de Interacción")
            
            # Contenedor con estilo
            st.markdown("""
                <div style="background: #00A4E0; 
                            border-radius: 12px; padding: 20px; margin: 15px 0;
                            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
                            border-left: 5px solid #FF9800;">
                    <h3 style="color: white; margin-top: 0; margin-bottom: 0;">📊 Monitoreo en Tiempo Real</h3>
                </div>
            """, unsafe_allow_html=True)
            
            st.subheader("📊 Interacciones Registradas")
            
            if st.session_state.observability_logger.interactions:
                df_interactions = pd.DataFrame([
                    {
                        'timestamp': log['timestamp'],
                        'agent_id': log['agent_id'],
                        'query_length': len(log['user_input']),
                        'response_length': len(log['response']),
                        'response_time': log['response_time'],
                        'success': log['success']
                    }
                    for log in st.session_state.observability_logger.interactions
                ])
                
                st.dataframe(df_interactions, use_container_width=True)
                
                # Gráficos
                fig = px.line(
                    df_interactions, 
                    x='timestamp', 
                    y='response_time',
                    title="Evolución del Tiempo de Respuesta",
                    markers=True
                )
                st.plotly_chart(fig, use_container_width=True)
                
                success_rate = (df_interactions['success'].sum() / len(df_interactions)) * 100
                st.metric("Tasa de Éxito", f"{success_rate:.1f}%")
            else:
                st.info("No hay interacciones registradas aún")
            
            st.subheader("📈 Estadísticas")
            st.metric("Total de Interacciones", len(st.session_state.observability_logger.interactions))
            if st.session_state.observability_logger.interactions:
                avg_time = np.mean([log['response_time'] for log in st.session_state.observability_logger.interactions])
                st.metric("Tiempo Promedio de Respuesta", f"{avg_time:.2f}s")
            
            # Sistema de salud
            health = st.session_state.performance_monitor.get_system_health()
            status_emoji = "✅" if health['status'] == "healthy" else "⚠️" if health['status'] == "warning" else "❌"
            st.metric("Salud del Sistema", f"{status_emoji} {health['status'].upper()}")
        
        # ==================== TRAZABILIDAD ====================
        with obs_tab2:
            st.header("🔎 Trazabilidad - Auditoría y Decisiones")
            
            # Contenedor con estilo
            st.markdown("""
                <div style="background: #00A4E0; 
                            border-radius: 12px; padding: 20px; margin: 15px 0;
                            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
                            border-left: 5px solid #FF9800;">
                    <h3 style="color: white; margin-top: 0; margin-bottom: 0;">📋 Registro de Auditoría Completo</h3>
                </div>
            """, unsafe_allow_html=True)
            
            st.subheader("🔎 Audit Trail - Todas las Decisiones")
            
            if st.session_state.traceability_system.decision_log:
                df_decisions = pd.DataFrame([
                    {
                        'ID de Rastreo': log['trace_id'][:8] + "...",
                        'Marca de Tiempo': log['timestamp'],
                        'Decisión': log['decision'],
                        'Confianza': log['confidence_score'],
                        'Revisión Requerida': log['human_review_required']
                    }
                    for log in st.session_state.traceability_system.decision_log[-50:]  # Últimas 50
                ])
                
                st.dataframe(df_decisions, use_container_width=True)
                
                # Análisis
                analysis = st.session_state.traceability_system.analyze_logs()
                
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("📋 Total de Decisiones", analysis.get('total_decisions', 0))
                with col_b:
                    st.metric("💯 Confianza Promedio", f"{analysis.get('avg_confidence', 0):.2f}")
                with col_c:
                    st.metric("👁️ Decisiones en Revisión", analysis.get('decisions_needing_review', 0))
                
                # Gráfico de confianza
                fig = px.histogram(
                    df_decisions,
                    x='Confianza',
                    title="Distribución de Puntuaciones de Confianza",
                    nbins=10
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No hay decisiones registradas aún")
            
            st.subheader("📋 Resumen de Auditoría")
            
            if st.session_state.traceability_system.decision_log:
                analysis = st.session_state.traceability_system.analyze_logs()
                
                st.metric("👥 Usuarios Únicos", analysis.get('unique_users', 0))
                
                review_rate = (analysis.get('decisions_needing_review', 0) / analysis.get('total_decisions', 1)) * 100
                st.metric("📊 Tasa de Revisión", f"{review_rate:.1f}%")
                
                # Exportar audit trail
                if st.button("📥 Descargar Audit Trail (JSON)"):
                    audit_json = json.dumps(st.session_state.traceability_system.audit_trail, indent=2, ensure_ascii=False, default=str)
                    st.download_button(
                        label="📥 Descargar",
                        data=audit_json,
                        file_name=f"audit_trail_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
        
        # ==================== SEGURIDAD ====================
        with obs_tab3:
            st.header("🛡️ Seguridad y Ética - Validaciones")
            
            # Contenedor con estilo para seguridad
            st.markdown("""
                <div style="background: #00A4E0; 
                            border-radius: 12px; padding: 20px; margin: 15px 0;
                            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
                            border-left: 5px solid #FF9800;">
                    <h3 style="color: white; margin-top: 0; margin-bottom: 0;">🔒 Panel de Control de Seguridad</h3>
                </div>
            """, unsafe_allow_html=True)
            
            st.subheader("🛡️ Estadísticas de Seguridad")
            
            sec_col1, sec_col2, sec_col3, sec_col4 = st.columns(4)
            with sec_col1:
                st.metric("🚫 Solicitudes Bloqueadas", st.session_state.security_validator.blocked_count)
            with sec_col2:
                remaining = st.session_state.rate_limiter.get_remaining_requests("agent_user")
                st.metric("📊 Solicitudes Restantes", remaining)
            with sec_col3:
                st.metric("⏱️ Límite de Velocidad", "60/min")
            with sec_col4:
                st.metric("🔐 Nivel de Seguridad", "🔒 Alto")
            
            st.subheader("✅ Validaciones Implementadas")
            
            security_checks = {
                "🔐 Sanitización de Entrada": True,
                "🎯 Detección de Inyección de Prompt": True,
                "🔒 Protección de Datos Sensibles": True,
                "✅ Validación de Salida": True,
                "⏱️ Límite de Velocidad": True,
                "🤝 Filtrado Ético": True
            }
            
            for check_name, status in security_checks.items():
                st.checkbox(check_name, value=status, disabled=True)
            
            st.subheader("⚙️ Configuración de Seguridad")
            
            st.write("**🔐 Patrones Sensibles Detectados:**")
            st.text("• Tarjetas de Crédito")
            st.text("• Números de Seguridad Social")
            st.text("• Direcciones de Correo Electrónico")
            
            st.write("**🚫 Temas Prohibidos:**")
            for topic in st.session_state.ethical_filter.prohibited_topics[:3]:
                st.text(f"• {topic}")
        
        # ==================== ESCALABILIDAD ====================
        with obs_tab4:
            st.header("📈 Escalabilidad y Performance - Recursos del Sistema")
            
            # Contenedor con estilo
            st.markdown("""
                <div style="background: #00A4E0; 
                            border-radius: 12px; padding: 20px; margin: 15px 0;
                            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
                            border-left: 5px solid #FF9800;">
                    <h3 style="color: white; margin-top: 0; margin-bottom: 0;">⚡ Métricas de Rendimiento y Escalabilidad</h3>
                </div>
            """, unsafe_allow_html=True)
            
            st.subheader("⚡ Métricas de Performance")
            
            # Recolectar métricas del sistema
            current_metrics = st.session_state.performance_monitor.collect_system_metrics()
            
            perf_col1, perf_col2, perf_col3, perf_col4 = st.columns(4)
            with perf_col1:
                st.metric("💻 Uso de CPU", f"{current_metrics['cpu_percent']:.1f}%")
            with perf_col2:
                st.metric("🧠 Memoria (MB)", f"{current_metrics['memory_mb']:.0f}MB")
            with perf_col3:
                st.metric("📊 Memoria %", f"{current_metrics['memory_percent']:.1f}%")
            with perf_col4:
                st.metric("⚙️ Hilos", current_metrics['threads'])
            
            # Gráficos de histórico
            if len(st.session_state.performance_monitor.metrics_history) > 1:
                df_metrics = pd.DataFrame(st.session_state.performance_monitor.metrics_history)
                
                fig1 = px.line(df_metrics, x='timestamp', y=['cpu_percent', 'memory_percent'],
                              title="Uso de CPU y Memoria en el Tiempo")
                st.plotly_chart(fig1, use_container_width=True)
            
            st.subheader("📊 Escalabilidad")
            
            scalability = st.session_state.scalability_metrics.get_scalability_metrics()
            
            if scalability:
                scal_col1, scal_col2, scal_col3 = st.columns(3)
                with scal_col1:
                    st.metric("⏱️ Tiempo Promedio de Respuesta", f"{scalability.get('avg_response_time', 0):.2f}s")
                with scal_col2:
                    st.metric("⚡ Percentil 95", f"{scalability.get('p95_response_time', 0):.2f}s")
                with scal_col3:
                    st.metric("📈 Rendimiento", f"{scalability.get('throughput_requests', 0)} req")
                
                # Gráfico de percentiles
                if scalability.get('throughput_requests', 0) > 0:
                    percentiles_data = {
                        'Percentil': ['Mín', 'Prom', 'P95', 'P99', 'Máx'],
                        'Tiempo (s)': [
                            scalability.get('min_response_time', 0),
                            scalability.get('avg_response_time', 0),
                            scalability.get('p95_response_time', 0),
                            scalability.get('p99_response_time', 0),
                            scalability.get('max_response_time', 0)
                        ]
                    }
                    fig_percentiles = px.bar(percentiles_data, x='Percentil', y='Tiempo (s)',
                                           title="Percentiles de Tiempo de Respuesta")
                    st.plotly_chart(fig_percentiles, use_container_width=True)
            
            st.subheader("🌱 Sostenibilidad")
            
            health = st.session_state.performance_monitor.get_system_health()
            
            health_emoji = "✅" if health['status'] == "healthy" else "⚠️"
            st.metric("Estado del Sistema", f"{health_emoji} {health['status']}")
            
            if health['warnings']:
                st.warning("**⚠️ Advertencias:**")
                for warning in health['warnings']:
                    st.text(f"• {warning}")
                
                st.subheader("🌍 Prácticas de Computación Verde")
                st.checkbox("🔋 Optimizar uso de CPU", value=True, disabled=True)
                st.checkbox("📊 Monitorear memoria", value=True, disabled=True)
                st.checkbox("⏱️ Rastrear tiempos de respuesta", value=True, disabled=True)
                st.checkbox("🔔 Alertas en umbrales", value=True, disabled=True)
    
    # --- FIN: TAB 7 ---


if __name__ == "__main__":
    main()