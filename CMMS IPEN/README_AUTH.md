# 🔧 Sistema CMMS IPEN con Autenticación JWT

Sistema de Gestión de Mantenimiento Computarizado (CMMS) para el Instituto Peruano de Energía Nuclear (IPEN) con **autenticación JWT completa** y funcionalidades avanzadas similares a Fracttal One.

## 🚀 Características Principales

- 🛡️ **Autenticación JWT** con contraseñas encriptadas (bcrypt)
- 📊 **Dashboard interactivo** con métricas en tiempo real
- 🔧 **Gestión completa de equipos** y mantenimiento
- 📋 **Órdenes de trabajo** con workflow completo
- 📦 **Control de inventario** y repuestos
- 🔔 **Sistema de alertas** y notificaciones
- 👥 **Gestión de usuarios** con roles y permisos
- 📈 **Reportes y análisis** con gráficos interactivos
- 🌐 **API REST completa** con documentación automática

## 🏗️ Arquitectura del Sistema

```
CMMS IPEN/
├── 🖥️ Backend (FastAPI)
│   ├── app/
│   │   ├── main.py                 # API principal con JWT auth
│   │   └── models/                 # Modelos Pydantic
├── 🗄️ Base de Datos
│   ├── database/
│   │   ├── 01_create_tables.sql    # Schema completo (28 tablas)
│   │   ├── 02_initial_data.sql     # Datos iniciales
│   │   └── migrations/
├── 🌐 Frontend
│   ├── web/
│   │   ├── dashboard.html          # Dashboard principal
│   │   ├── login.html              # Autenticación
│   │   └── test_auth.html          # Pruebas del sistema
├── ⚙️ Utilidades
│   ├── setup_database.py           # Configuración DB
│   ├── crear_usuarios.py           # Gestor de usuarios
│   ├── iniciar_dashboard.py        # Servidor web
│   └── test_connection.py          # Pruebas de conexión
└── 📖 Documentación
    ├── README.md                   # Documentación original
    ├── README_AUTH.md              # Esta guía de autenticación
    └── COMO_CONECTARSE.md          # Guía de conexión
```

## 🛠️ Instalación y Configuración

### 📋 Prerrequisitos

- **Python 3.8+**
- **MariaDB/MySQL Server**
- **Acceso a VPS** (161.132.37.210)

### 🔧 Instalación de Dependencias

```bash
# Dependencias principales
pip install fastapi uvicorn mysql-connector-python python-dotenv

# Dependencias de autenticación
pip install bcrypt python-jose[cryptography] python-multipart

# Opcional: para desarrollo
pip install pytest requests
```

### 🗄️ Configuración de Base de Datos

1. **Crear la base de datos:**
   ```bash
   python setup_database.py
   ```

2. **Insertar datos iniciales:**
   ```bash
   python insert_initial_data.py
   ```

3. **Verificar conexión:**
   ```bash
   python verify_database.py
   ```

### 👥 Configuración de Usuarios

```bash
# Gestión interactiva de usuarios
python crear_usuarios.py

# Usuarios por defecto disponibles:
# Usuario: admin, Contraseña: admin123
# Usuario: rchan, Contraseña: (consultar con administrador)
```

### 🚀 Iniciar el Sistema

#### Opción 1: Servidores Separados (Recomendado para desarrollo)

```bash
# Terminal 1: API Backend (Puerto 8000)
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Servidor Web (Puerto 3000)
cd web
python -m http.server 3000
```

#### Opción 2: Servidor Integrado

```bash
python iniciar_dashboard.py
```

## 🌐 Acceso al Sistema

| Servicio | URL | Descripción |
|----------|-----|-------------|
| 🏠 **Dashboard** | http://localhost:3000/dashboard.html | Panel principal del sistema |
| 🔐 **Login** | http://localhost:3000/login.html | Página de autenticación |
| 🧪 **Pruebas** | http://localhost:3000/test_auth.html | Sistema de pruebas de auth |
| 📚 **API Docs** | http://localhost:8000/docs | Documentación Swagger |
| 🔍 **API Redoc** | http://localhost:8000/redoc | Documentación alternativa |

## 🔐 Sistema de Autenticación

### Características de Seguridad

- ✅ **Contraseñas encriptadas** con bcrypt
- ✅ **Tokens JWT** con expiración configurable
- ✅ **Validación de tokens** en todos los endpoints protegidos
- ✅ **Redirección automática** al login si no autenticado
- ✅ **Información de usuario** en navbar con dropdown
- ✅ **Cierre de sesión** seguro

### Flujo de Autenticación

1. **Login:** Usuario ingresa credenciales → Sistema valida → JWT generado
2. **Navegación:** Cada petición incluye token → Validación automática
3. **Expiración:** Token inválido → Redirección a login automática
4. **Logout:** Eliminación de token → Redirección a login

### Credenciales de Prueba

| Usuario | Contraseña | Rol | Descripción |
|---------|------------|-----|-------------|
| `admin` | `admin123` | Administrador | Acceso completo al sistema |
| `rchan` | *(consultar)* | Técnico/Supervisor | Usuario del área de mantenimiento |

## 🗄️ Base de Datos

### Servidor de Producción

- 🖥️ **Servidor:** 161.132.37.210:3306
- 🗄️ **Base de datos:** cmms
- 👤 **Usuario:** cmms_user
- 🔒 **Contraseña:** (configurada en entorno)

### Estructura de Tablas (28 tablas principales)

```sql
-- Gestión de Usuarios y Seguridad
usuarios, roles_usuario, permisos, sesiones_usuario

-- Equipos y Mantenimiento  
equipos, tipos_equipo, fabricantes, modelos_equipo
mantenimientos_preventivos, mantenimientos_correctivos

-- Órdenes de Trabajo
ordenes_trabajo, estados_orden, prioridades_orden, tipos_trabajo

-- Inventario y Repuestos
inventario, repuestos, movimientos_inventario, categorias_repuesto

-- Organización
areas, ubicaciones, centros_costo

-- Notificaciones y Reportes
notificaciones, tipos_notificacion, reportes, configuraciones
```

## 🔧 API Endpoints Principales

### 🔐 Autenticación
- `POST /login` - Iniciar sesión (Form data: username, password)
- `GET /health` - Estado del sistema (requiere auth)

### 📊 Dashboard
- `GET /dashboard` - Métricas principales (requiere auth)
- `GET /alertas` - Alertas del sistema (requiere auth)

### 🔧 Equipos
- `GET /equipos` - Lista de equipos (requiere auth)
- `POST /equipos` - Crear equipo (requiere auth)
- `PUT /equipos/{id}` - Actualizar equipo (requiere auth)

### 📋 Órdenes de Trabajo
- `GET /ordenes-trabajo` - Lista de órdenes (requiere auth)
- `POST /ordenes-trabajo` - Crear orden (requiere auth)
- `PUT /ordenes-trabajo/{id}` - Actualizar orden (requiere auth)

### Uso de la API

```bash
# 1. Login para obtener token
curl -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"

# 2. Usar token en peticiones
curl -X GET "http://localhost:8000/dashboard" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## 🧪 Testing del Sistema

### Página de Pruebas Automáticas

Accede a `http://localhost:3000/test_auth.html` para:

- ✅ **Probar conexión** con la API
- 🔐 **Verificar autenticación** con credenciales
- 🛡️ **Validar endpoints protegidos**
- 🔑 **Gestión de tokens** JWT
- 📊 **Monitoreo en tiempo real**

### Pruebas Manuales

```bash
# Probar conexión directa
python test_connection.py

# Verificar base de datos
python verify_database.py

# Consultor de datos
python cmms_consultor.py
```

### Casos de Prueba

1. **✅ Login Exitoso**
   - Usuario: `admin`, Password: `admin123`
   - Debe generar token JWT válido

2. **❌ Login Fallido**
   - Credenciales incorrectas
   - Debe retornar error 401

3. **🛡️ Endpoints Protegidos**
   - Sin token: Error 403
   - Con token: Datos JSON

4. **⏰ Token Expirado**
   - Redirección automática a login

## 🚨 Troubleshooting

### Problemas Comunes

**❌ Error de conexión a la base de datos**
```bash
# Verificar conexión VPS
python test_connection.py
```

**❌ Token JWT inválido o expirado**
- Revisar en test_auth.html el estado del token
- Hacer login nuevamente
- Verificar configuración del servidor

**❌ Endpoints devuelven 403 Forbidden**
- Normal sin autenticación
- Usar login.html para obtener token
- Verificar headers de Authorization

**❌ Error al crear usuarios**
- Verificar datos iniciales: `python insert_initial_data.py`
- Comprobar foreign keys en tablas relacionadas

**❌ CORS Errors en el navegador**
- El servidor API incluye configuración CORS
- Verificar que ambos servidores estén corriendo

### Logs del Sistema

```bash
# Ver logs de la API
# Los logs aparecen en la terminal donde se ejecuta uvicorn

# Revisar conexiones en tiempo real
# Observar requests en terminal de la API

# Debugging del frontend
# Usar Developer Tools del navegador (F12)
```

## 🔄 Desarrollo y Contribución

### Estructura del Código

- **Backend:** FastAPI con autenticación JWT
- **Frontend:** HTML5 + Bootstrap 5 + Chart.js + Vanilla JS
- **Base de datos:** MariaDB con 28 tablas relacionales
- **Autenticación:** bcrypt + python-jose
- **Almacenamiento:** localStorage para tokens del cliente

### Flujo de Datos

```mermaid
graph TD
    A[Usuario] --> B[Login Page]
    B --> C[FastAPI /login]
    C --> D[Validate Credentials]
    D --> E[Generate JWT Token]
    E --> F[Store in localStorage]
    F --> G[Dashboard Page]
    G --> H[API Requests with JWT]
    H --> I[Token Validation]
    I --> J[Protected Data]
```

### Próximas Características

- [ ] 📱 Aplicación móvil
- [ ] 📧 Notificaciones por email  
- [ ] 📈 Reportes avanzados
- [ ] 🔄 Sincronización offline
- [ ] 🌍 Internacionalización
- [ ] 🔔 WebSocket notifications
- [ ] 📊 Dashboard personalizable

## 🔧 Configuración Avanzada

### Variables de Entorno

```bash
# .env
DB_HOST=161.132.37.210
DB_PORT=3306
DB_USER=cmms_user
DB_PASSWORD=your_password
DB_NAME=cmms

# JWT Configuration
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS Configuration
ALLOW_ORIGINS=["http://localhost:3000", "http://localhost:8080"]
```

### Personalización

```python
# Modificar tiempo de expiración de tokens
ACCESS_TOKEN_EXPIRE_MINUTES = 60  # 1 hora

# Agregar nuevos endpoints protegidos
@app.get("/nuevo-endpoint")
async def nuevo_endpoint(current_user: dict = Depends(get_current_user)):
    return {"data": "protegido"}
```

## 📝 Licencia

Proyecto desarrollado para el Instituto Peruano de Energía Nuclear (IPEN).

## 👨‍💻 Contacto y Soporte

Para soporte técnico o consultas sobre el sistema, contactar al equipo de desarrollo del CMMS IPEN.

---

**📅 Última actualización:** 26 de Septiembre 2025  
**🏢 Organización:** Instituto Peruano de Energía Nuclear (IPEN)  
**⚡ Estado:** Sistema operativo con autenticación JWT completa  
**🔐 Seguridad:** Implementado con bcrypt + JWT + CORS