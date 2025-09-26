# 🔧 CMMS IPEN System

Sistema de Gestión de Mantenimiento Computarizado (CMMS) desarrollado para el Instituto Peruano de Energía Nuclear (IPEN).

## 🌟 Características Principales

- 🔐 **Autenticación JWT** con roles y permisos
- 📊 **Dashboard interactivo** con métricas en tiempo real
- 🎨 **Tema oscuro profesional** estilo GitHub
- 📱 **Diseño responsive** para todos los dispositivos
- ⚡ **API REST moderna** con FastAPI
- 🗄️ **Base de datos robusta** MariaDB con 28 tablas
- 📈 **Visualizaciones** con Chart.js
- 🛡️ **Seguridad avanzada** con encriptación bcrypt

## 🛠️ Stack Tecnológico

### Backend
- **FastAPI** - Framework web moderno para Python
- **MariaDB** - Base de datos empresarial
- **JWT + Bcrypt** - Autenticación y seguridad
- **Uvicorn** - Servidor ASGI de alto rendimiento

### Frontend  
- **HTML5 + CSS3** - Estructura y estilos modernos
- **JavaScript ES6+** - Interactividad del cliente
- **Bootstrap 5** - Framework UI responsive
- **Chart.js** - Gráficos interactivos
- **Font Awesome** - Iconografía profesional

### Base de Datos
- **MariaDB 10.11.14** - Motor de base de datos
- **28 tablas relacionales** - Esquema completo CMMS
- **Índices optimizados** - Rendimiento de consultas
- **Triggers y procedimientos** - Lógica de negocio

## 🚀 Instalación y Configuración

### Prerrequisitos
```bash
- Python 3.8+
- MariaDB/MySQL 5.7+
- Git
```

### 1. Clonar el repositorio
```bash
git clone https://github.com/devRCR/cmms-ipen-system.git
cd cmms-ipen-system
```

### 2. Configurar la base de datos
```bash
# Ejecutar scripts SQL en orden:
mysql -u root -p < database/01_create_tables.sql
mysql -u root -p < database/02_initial_data.sql
```

### 3. Instalar dependencias Python
```bash
pip install fastapi uvicorn mysql-connector-python bcrypt python-jose python-multipart
```

### 4. Configurar conexión a BD
```bash
# Editar configuración en setup_database.py o crear .env
```

### 5. Crear usuarios del sistema
```bash
python crear_usuarios.py
```

### 6. Iniciar el servidor
```bash
# Servidor API (puerto 8000)
python -m uvicorn app.main:app --reload

# Servidor web (puerto 3000)
python -m http.server 3000 --directory web
```

## 🎯 Uso del Sistema

### Acceso al Sistema
- **Producción:** `http://localhost:3000/login.html`
- **Desarrollo:** `http://localhost:3000/login_dev.html`
- **Dashboard:** `http://localhost:3000/dashboard.html`

### Usuarios Predeterminados
| Usuario | Contraseña | Rol |
|---------|------------|-----|
| admin | admin123 | Administrador |
| almacenista | almacen123 | Almacén |
| supervisor1 | supervisor123 | Supervisor |
| tecnico1 | tecnico123 | Técnico |
| solicitante1 | solicitante123 | Solicitante |

## 📊 Funcionalidades

### Dashboard Principal
- ✅ Métricas de equipos y órdenes de trabajo
- ✅ Gráficos interactivos por estado
- ✅ Alertas del sistema en tiempo real
- ✅ Estado del inventario
- ✅ Lista de equipos registrados

### Gestión de Usuarios
- ✅ Autenticación segura con JWT
- ✅ Roles y permisos granulares
- ✅ Encriptación de contraseñas
- ✅ Sesiones persistentes

### API REST
- ✅ Endpoints protegidos con JWT
- ✅ Validación de datos con Pydantic
- ✅ Documentación automática (Swagger)
- ✅ CORS configurado

## 🔧 Scripts Utilitarios

```bash
# Configurar passwords de usuarios
python configurar_passwords.py

# Verificar credenciales
python verificar_credenciales.py

# Insertar datos de prueba
python insertar_datos_prueba.py

# Consultor especializado
python cmms_consultor.py
```

## 📁 Estructura del Proyecto

```
cmms-ipen-system/
├── app/
│   └── main.py              # API FastAPI principal
├── database/
│   ├── 01_create_tables.sql # Schema de base de datos
│   └── 02_initial_data.sql  # Datos iniciales
├── web/
│   ├── login.html           # Login producción
│   ├── login_dev.html       # Login desarrollo
│   ├── dashboard.html       # Dashboard principal
│   └── test_auth.html       # Pruebas de auth
├── *.py                     # Scripts de utilidad
├── .gitignore              # Archivos ignorados
└── README.md               # Este archivo
```

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Agrega nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

## 👨‍💻 Autor

**devRCR** - *Desarrollo inicial* - [GitHub](https://github.com/devRCR)

## 🙏 Agradecimientos

- Instituto Peruano de Energía Nuclear (IPEN)
- Comunidad FastAPI
- Contribuidores de Bootstrap y Chart.js

---

⭐ **Si este proyecto te ha sido útil, no olvides darle una estrella en GitHub!** ⭐