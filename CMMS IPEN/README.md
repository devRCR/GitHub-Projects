# CMMS IPEN - Sistema de Gestión de Mantenimiento

Sistema de Gestión de Mantenimiento Asistido por Computadora (CMMS) desarrollado específicamente para el Instituto Peruano de Energía Nuclear (IPEN), inspirado en las funcionalidades de Fracttal One.

## 🚀 Características Principales

### Módulos Funcionales
- **Gestión de Equipos**: Registro completo de equipos con códigos, ubicaciones, especificaciones técnicas
- **Órdenes de Trabajo**: Creación, asignación y seguimiento de trabajos de mantenimiento
- **Mantenimiento Preventivo**: Programación automática basada en frecuencias configurables
- **Recursos Humanos y Roles**: Gestión de usuarios, roles y permisos por áreas
- **Hoja de Vida del Equipo**: Historial completo de mantenimientos y eventos
- **Repuestos y Logística**: Control de inventario, movimientos y solicitudes
- **Ubicación Física**: Gestión jerárquica de plantas, pisos, salas y áreas
- **Notificaciones y Alertas**: Sistema automático de alertas por vencimientos y eventos
- **Costos**: Seguimiento de costos de mantenimiento, mano de obra y materiales

### Dashboard y Métricas
- OTs en revisión, finalizadas y pendientes con atraso
- Porcentaje de cumplimiento de mantenimiento preventivo
- Estado de equipos (operativos, detenidos, en mantenimiento)
- Paradas planificadas y no planificadas
- Solicitudes de trabajo pendientes

## 📋 Prerrequisitos

- Python 3.8+
- MariaDB 10.5+
- VPS con acceso SSH (para la base de datos)

## 🛠 Instalación y Configuración

### 1. Configurar la Base de Datos

1. **Configurar credenciales**:
   ```bash
   cp .env.example .env
   # Editar .env con los datos de tu VPS
   ```

2. **Ejecutar la configuración de base de datos**:
   ```bash
   python setup_database.py
   ```

   Este script:
   - Verifica la conexión a tu VPS MariaDB
   - Crea la base de datos `cmms` si no existe
   - Ejecuta todas las tablas necesarias
   - Carga datos iniciales básicos
   - Crea un usuario administrador por defecto

### 2. Estructura de la Base de Datos

#### Tablas Principales
- `equipos`: Información completa de equipos
- `usuarios`: Usuarios del sistema con roles
- `areas`: Departamentos y áreas de trabajo
- `ubicaciones`: Ubicaciones físicas jerárquicas
- `ordenes_trabajo`: Órdenes de trabajo completas
- `tareas`: Tareas específicas dentro de órdenes
- `planes_mantenimiento`: Planes de mantenimiento preventivo
- `repuestos`: Catálogo de repuestos y materiales
- `movimientos_stock`: Movimientos de inventario
- `notificaciones`: Sistema de alertas y notificaciones
- `historial_mantenimiento`: Historial completo de equipos

#### Funcionalidades Avanzadas
- **Procedimientos almacenados** para cálculos automáticos
- **Triggers** para actualizaciones automáticas
- **Vistas** optimizadas para reportes
- **Índices** para consultas rápidas

### 3. Credenciales por Defecto

**Usuario Administrador:**
- **Usuario**: `admin`
- **Contraseña**: `admin123`
- ⚠️ **IMPORTANTE**: Cambiar inmediatamente en producción

## 🎯 Próximos Pasos

Una vez que hayas ejecutado `setup_database.py` exitosamente:

1. **Verificar la conexión**: Conéctate a tu base de datos y verifica que las tablas se crearon
2. **Configurar el backend Python**: Instalar dependencias y crear la API REST
3. **Desarrollar los modelos**: Crear modelos Pydantic para la API
4. **Implementar endpoints**: APIs para cada módulo funcional
5. **Crear el frontend**: Interfaz web para el dashboard y módulos

## 📁 Estructura del Proyecto

```
CMMS IPEN/
├── database/
│   ├── 01_create_tables.sql      # Creación de todas las tablas
│   ├── 02_initial_data.sql       # Datos iniciales básicos
│   └── migrations/               # Futuras migraciones
├── app/
│   ├── models/                   # Modelos de datos
│   ├── routers/                  # Endpoints de la API
│   ├── services/                 # Lógica de negocio
│   └── utils/                    # Utilidades
├── setup_database.py             # Script de configuración
├── .env.example                  # Plantilla de configuración
└── README.md                     # Este archivo
```

## 🔧 Scripts Útiles

### Configurar Base de Datos
```bash
python setup_database.py
```

### Verificar Conexión
Puedes usar cualquier cliente MySQL/MariaDB para conectarte:
```sql
USE cmms;
SHOW TABLES;
SELECT COUNT(*) FROM equipos;
```

## 📊 Modelo de Datos

El sistema está diseñado siguiendo las mejores prácticas:

- **Normalización**: Base de datos normalizada para evitar redundancia
- **Relaciones**: Foreign keys para integridad referencial
- **Auditoría**: Campos `created_at` y `updated_at` en todas las tablas
- **Soft Delete**: Campo `activo` para eliminación lógica
- **Escalabilidad**: Estructura preparada para crecimiento

## 🔒 Seguridad

- Contraseñas hasheadas con bcrypt
- Roles y permisos granulares
- Validación de entrada en todos los endpoints
- Logs de auditoría para cambios críticos

## 📈 Métricas y Reportes

El sistema incluye vistas predefinidas para:
- Estado general de equipos
- Órdenes de trabajo por estado
- Stock de repuestos con alertas
- Costos de mantenimiento por período
- Indicadores KPI de mantenimiento

## 🤝 Contribución

Este sistema está en desarrollo activo. Para contribuir:

1. Reporta bugs o solicita funcionalidades
2. Sugiere mejoras en la estructura
3. Comparte casos de uso específicos del IPEN

## 📞 Soporte

Para soporte técnico o preguntas sobre implementación, contacta al equipo de desarrollo.

---

**Instituto Peruano de Energía Nuclear (IPEN)**  
Sistema CMMS v1.0