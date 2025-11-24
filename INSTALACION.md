# Requisitos e Instalación - VitalBot con IL3.1-IL3.4

## 📦 Dependencias Requeridas

### Python Version
- **Python 3.9+** (probado con 3.11.9)

### Librerías Principales

```
streamlit>=1.28.0                    # Framework web
openai>=1.0.0                         # API de OpenAI
langchain>=0.1.0                      # Framework para LLM
langchain-openai>=0.0.1               # Integración LangChain + OpenAI
pandas>=2.0.0                         # Análisis de datos
numpy>=1.24.0                         # Computación numérica
scikit-learn>=1.3.0                   # ML utilities (cosine_similarity)
plotly>=5.14.0                        # Visualizaciones interactivas
psutil>=5.9.0                         # Monitoreo de recursos
python-dotenv>=1.0.0                  # Variables de entorno
```

## 🔧 Instalación

### Paso 1: Clonar o descargar el proyecto

```bash
cd C:\Users\Faeni\Desktop\Prueba2-main
```

### Paso 2: Crear virtual environment (recomendado)

```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

### Paso 3: Instalar dependencias

```bash
pip install -r requirements.txt
```

### Paso 4: Configurar variables de entorno

Crear archivo `.env` en la raíz del proyecto:

```
GITHUB_TOKEN=tu_token_aqui
GITHUB_BASE_URL=https://models.inference.ai.azure.com
```

### Paso 5: Ejecutar la aplicación

```bash
streamlit run prueba.py
```

---

## 📋 Archivo requirements.txt

```
streamlit==1.28.1
openai==1.3.5
langchain==0.1.0
langchain-openai==0.0.2
pandas==2.1.1
numpy==1.24.3
scikit-learn==1.3.1
plotly==5.17.0
psutil==5.9.5
python-dotenv==1.0.0
```

### Instalar desde requirements.txt

```bash
pip install -r requirements.txt
```

---

## 🔑 Configuración de Credenciales

### Opción 1: Archivo .env (Recomendado)

Crear `.env`:
```
GITHUB_TOKEN=ghu_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GITHUB_BASE_URL=https://models.inference.ai.azure.com
```

### Opción 2: Variables de Entorno (Windows)

```powershell
$env:GITHUB_TOKEN = "ghu_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
$env:GITHUB_BASE_URL = "https://models.inference.ai.azure.com"
```

### Opción 3: Variables de Entorno (Linux/Mac)

```bash
export GITHUB_TOKEN="ghu_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export GITHUB_BASE_URL="https://models.inference.ai.azure.com"
```

---

## ✅ Verificación de Instalación

### Verificar Python
```bash
python --version
# Debería mostrar: Python 3.9+
```

### Verificar pip
```bash
pip --version
```

### Verificar dependencias
```bash
pip list
# Buscar streamlit, openai, langchain, etc.
```

### Verificar token
```bash
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('Token:', os.getenv('GITHUB_TOKEN')[:10] + '...')"
```

---

## 🐳 Instalación con Docker (Opcional)

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY prueba.py .
COPY .env .

EXPOSE 8501

CMD ["streamlit", "run", "prueba.py"]
```

### Construir imagen

```bash
docker build -t vitalbot:latest .
```

### Ejecutar contenedor

```bash
docker run -p 8501:8501 \
  -e GITHUB_TOKEN=tu_token \
  -e GITHUB_BASE_URL=https://models.inference.ai.azure.com \
  vitalbot:latest
```

---

## 🚀 Ejecutar la Aplicación

### Opción 1: Local (Recomendado para desarrollo)

```bash
streamlit run prueba.py
```

Abrirá automáticamente: `http://localhost:8501`

### Opción 2: Especificar puerto

```bash
streamlit run prueba.py --server.port 8502
```

### Opción 3: Modo headless

```bash
streamlit run prueba.py --logger.level=debug --client.showErrorDetails=true
```

---

## 📊 Estructura de Archivos

```
Prueba2-main/
├── prueba.py                 # Aplicación principal
├── requirements.txt          # Dependencias
├── .env                      # Variables de entorno (NO COMPARTIR)
├── .gitignore               # Ignorar archivos sensibles
├── INTEGRACION_IL3.md       # Documentación técnica
├── GUIA_USO.md              # Guía de usuario
├── README.md                # Este archivo
└── venv/                    # Virtual environment
```

---

## 🔒 Seguridad

### Proteger el token

1. **Nunca** compartir el token en:
   - Git commits
   - Redes sociales
   - Emails públicos
   - Logs

2. **Usar** `.gitignore`:
```
.env
*.log
*.db
venv/
__pycache__/
.streamlit/secrets.toml
```

3. **Rotar** tokens regularmente

### Acceso a la aplicación

Para acceso remoto seguro:

```bash
# SSH tunnel
ssh -L 8501:localhost:8501 user@remote-server

# Luego acceder a: http://localhost:8501
```

---

## 🐛 Troubleshooting

### Error: "ModuleNotFoundError: No module named 'streamlit'"

**Solución:**
```bash
pip install streamlit
# O desde requirements.txt
pip install -r requirements.txt
```

---

### Error: "GITHUB_TOKEN not found"

**Solución:**
1. Crear `.env` con el token
2. O establecer variable de entorno
3. Reiniciar la aplicación

---

### Error: "Could not resolve module 'psutil'"

**Solución:** Ya instalado, solo necesita reiniciar VS Code

---

### Error: "Connection timeout to Azure"

**Solución:**
1. Verificar conexión a internet
2. Verificar token válido
3. Verificar URL correcta

---

### Error: "Embeddings no generados"

**Solución:**
1. Tab 1 → Generar Embeddings
2. Esperar a que termine (puede tomar 10-30s)
3. Refresco de página si es necesario

---

## 📈 Performance Tuning

### Para mejorar velocidad

1. **Reducir documentos:**
   - Tab 2: Documentos menos numerosos

2. **Aumentar cache:**
   ```python
   # En prueba.py línea ~500
   @st.cache_resource
   def cached_embeddings():
       ...
   ```

3. **Usar modelo más pequeño:**
   ```python
   model="gpt-4o-mini"  # Más rápido que gpt-4o
   ```

---

### Para usar menos memoria

1. **Limitar histórico de métricas:**
   ```python
   if len(metrics_history) > 1000:
       metrics_history = metrics_history[-500:]
   ```

2. **Descargar y limpiar logs:**
   - Tab 7 → IL3.2 → Descargar
   - Limpiar st.session_state

---

## 🔄 Actualizar Dependencias

### Chequear actualizaciones

```bash
pip list --outdated
```

### Actualizar todas

```bash
pip install --upgrade -r requirements.txt
```

### Actualizar específico

```bash
pip install --upgrade streamlit
```

---

## 📊 Monitoreo de Recursos

### Ver uso de memoria

```bash
# Windows
tasklist | find "streamlit"
taskmgr  # Task Manager

# Linux
ps aux | grep streamlit
htop

# Mac
top -o memory | grep streamlit
```

---

## 🌐 Acceso Remoto

### Opción 1: Usar ngrok (rápido)

```bash
pip install pyngrok
pyngrok.connect(8501)
```

### Opción 2: Streamlit Cloud

1. Crear cuenta en https://streamlit.io
2. Conectar repo de GitHub
3. Deploy automático

### Opción 3: AWS/Azure/GCP

```bash
# EC2 Instance
streamlit run prueba.py --server.address=0.0.0.0 --server.port=80
```

---

## ✨ Recomendaciones

### Desarrollo
- Usar virtual environment
- Commitar solo prueba.py, requirements.txt, README
- NO commitar .env
- Usar VS Code + Python extension

### Producción
- Usar gunicorn/uvicorn
- Implementar SSL/TLS
- Usar secrets manager (AWS Secrets, Azure Key Vault)
- Monitorar logs continuamente
- Backups automáticos

### Testing
```bash
# Pytest
pip install pytest
pytest -v

# Linting
pip install pylint
pylint prueba.py
```

---

## 📞 Soporte

### Documentación oficial
- Streamlit: https://docs.streamlit.io
- OpenAI: https://platform.openai.com/docs
- LangChain: https://python.langchain.com

### Recursos
- GitHub Issues: Reportar bugs
- Stackoverflow: Preguntas generales
- Discord/Comunidades: Discusiones

---

## 🎓 Próximos Pasos

1. **Ejecutar aplicación** correctamente
2. **Generar embeddings** (Tab 1)
3. **Realizar consultas** (Tab 1)
4. **Ver dashboard** (Tab 7)
5. **Explorar** cada módulo IL3.1-IL3.4

---

## 📝 Changelog

### v1.0 - Noviembre 2025
- ✅ IL3.1 Observabilidad
- ✅ IL3.2 Trazabilidad  
- ✅ IL3.3 Seguridad
- ✅ IL3.4 Escalabilidad
- ✅ Dashboard completo
- ✅ Documentación

---

**Última actualización:** Noviembre 24, 2025
**Versión:** 1.0
**Estado:** ✅ Listo para producción
