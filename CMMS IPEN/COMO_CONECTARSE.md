# 🎯 CMMS IPEN - Guía de Conexión a la Base de Datos

## 📊 **Tu Base de Datos Está Lista**
- ✅ **28 tablas** creadas exitosamente
- ✅ **Datos iniciales** configurados
- ✅ **Usuario admin** listo (admin/admin123)
- ✅ **Conexión VPS** funcionando (161.132.37.210)

## 🔗 **4 FORMAS DE CONECTARTE Y VER TUS DATOS**

### 1. 🖥️ **Cliente Python Interactivo** (MÁS FÁCIL)
```bash
python cmms_consultor.py
```
**¿Qué puedes hacer?**
- 📊 Ver dashboard con métricas
- 🔧 Listar equipos y órdenes
- 📅 Ver estadísticas de mantenimiento
- 🔔 Revisar alertas pendientes
- 💻 Ejecutar consultas SQL personalizadas

**Perfecto para:** Consultas rápidas y monitoreo diario

---

### 2. 🌐 **Dashboard Web Visual** (MÁS BONITO)
```bash
python iniciar_dashboard.py
```
**¿Qué incluye?**
- 📈 Gráficos interactivos (Chart.js)
- 🎯 Métricas en tiempo real
- 🔔 Panel de alertas
- 📊 Estado de equipos y órdenes
- 🔄 Actualización automática cada 5 min

**Acceso directo:** http://localhost:8000 (después de iniciar)

---

### 3. 🔌 **API REST** (PARA DESARROLLADORES)
```bash
python app/main.py
```
**Endpoints disponibles:**
- `GET /dashboard` - Métricas generales
- `GET /equipos` - Lista de equipos
- `GET /ordenes-trabajo` - Órdenes de trabajo
- `GET /mantenimiento/planes` - Planes de mantenimiento
- `GET /inventario/repuestos` - Stock de repuestos
- `GET /alertas` - Alertas del sistema
- `GET /usuarios` - Usuarios del sistema

**Documentación:** http://localhost:8000/docs (Swagger automático)

---

### 4. 🛠️ **Herramientas de Base de Datos** (PROFESIONALES)

#### Opción A: **phpMyAdmin** (Recomendado)
- Instalar en tu VPS: `sudo apt install phpmyadmin`
- Configurar acceso web
- Interfaz visual completa para gestionar BD

#### Opción B: **MySQL Workbench** (Desktop)
- Descargar: https://dev.mysql.com/downloads/workbench/
- Conectar usando tus credenciales del VPS
- Herramientas avanzadas de administración

#### Opción C: **DBeaver** (Gratis y potente)
- Descargar: https://dbeaver.io/download/
- Cliente universal para bases de datos
- Conexión: MariaDB, Host: 161.132.37.210

---

## 🚀 **¿Por Dónde Empezar?**

### Para empezar AHORA mismo:
```bash
python cmms_consultor.py
```

### Para ver datos visuales:
```bash
python iniciar_dashboard.py
```

## 📋 **¿Qué Puedes Ver en Tu Sistema?**

### 📊 **Dashboard Principal**
- Total de equipos por estado
- Órdenes de trabajo activas  
- Mantenimientos vencidos
- Usuarios del sistema
- Stock de repuestos

### 🔧 **Gestión de Equipos**
- Lista completa de equipos
- Estado operativo de cada uno
- Ubicaciones y áreas asignadas
- Historial de mantenimiento

### 📝 **Órdenes de Trabajo**
- Estado de cada orden
- Prioridades asignadas
- Técnicos responsables
- Fechas de programación

### ⚙️ **Mantenimiento Preventivo**
- Planes configurados
- Frecuencias automáticas
- Próximos vencimientos
- Historial de cumplimiento

### 📦 **Inventario**
- Stock actual de repuestos
- Alertas de stock mínimo
- Valor del inventario
- Movimientos de stock

### 🔔 **Sistema de Alertas**
- Mantenimientos vencidos
- Stock crítico de repuestos
- Equipos fuera de servicio
- Órdenes atrasadas

---

## 🔑 **Credenciales de Conexión**

**Base de Datos:**
- Host: `161.132.37.210`
- Puerto: `3306`
- Usuario: `cmms_user`
- Contraseña: `Inv3st1g@c10n`
- Base de datos: `cmms`

**Usuario del Sistema:**
- Usuario: `admin`
- Contraseña: `admin123`
- ⚠️ **CAMBIAR EN PRODUCCIÓN**

---

## 📞 **¿Necesitas Ayuda?**

```bash
python iniciar_dashboard.py --help
```

O ejecuta cualquiera de los scripts para comenzar a explorar tu sistema CMMS completo!