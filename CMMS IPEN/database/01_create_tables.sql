-- Script de creación de tablas para CMMS IPEN
-- Basado en los módulos funcionales de Fracttal One
-- Base de datos: cmms

USE cmms;

-- ============================================================================
-- TABLAS BASE Y CONFIGURACIÓN
-- ============================================================================

-- Tabla de tipos de equipo
CREATE TABLE tipos_equipo (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    descripcion TEXT,
    prefijo_codigo VARCHAR(10),
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Tabla de fabricantes
CREATE TABLE fabricantes (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    contacto VARCHAR(100),
    telefono VARCHAR(20),
    email VARCHAR(100),
    direccion TEXT,
    sitio_web VARCHAR(200),
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Tabla de áreas/departamentos
CREATE TABLE areas (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    descripcion TEXT,
    codigo VARCHAR(20) UNIQUE,
    responsable_id INT,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Tabla de ubicaciones físicas (plantas, pisos, salas)
CREATE TABLE ubicaciones (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    codigo VARCHAR(50) UNIQUE,
    tipo ENUM('planta', 'piso', 'sala', 'exterior') NOT NULL,
    area_id INT,
    ubicacion_padre_id INT,
    descripcion TEXT,
    coordenadas VARCHAR(100), -- Para GPS o coordenadas internas
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (area_id) REFERENCES areas(id),
    FOREIGN KEY (ubicacion_padre_id) REFERENCES ubicaciones(id)
);

-- ============================================================================
-- GESTIÓN DE USUARIOS Y ROLES
-- ============================================================================

-- Tabla de roles
CREATE TABLE roles (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(50) NOT NULL UNIQUE,
    descripcion TEXT,
    permisos JSON, -- Almacenar permisos como JSON
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Tabla de usuarios
CREATE TABLE usuarios (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100),
    telefono VARCHAR(20),
    cargo VARCHAR(100),
    area_id INT,
    activo BOOLEAN DEFAULT TRUE,
    ultimo_acceso TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (area_id) REFERENCES areas(id)
);

-- Tabla intermedia para usuarios y roles (muchos a muchos)
CREATE TABLE usuarios_roles (
    id INT PRIMARY KEY AUTO_INCREMENT,
    usuario_id INT NOT NULL,
    rol_id INT NOT NULL,
    asignado_por INT,
    fecha_asignacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    FOREIGN KEY (rol_id) REFERENCES roles(id) ON DELETE CASCADE,
    FOREIGN KEY (asignado_por) REFERENCES usuarios(id),
    UNIQUE KEY unique_usuario_rol (usuario_id, rol_id)
);

-- Tabla intermedia para usuarios y áreas (un usuario puede trabajar en varias áreas)
CREATE TABLE usuarios_areas (
    id INT PRIMARY KEY AUTO_INCREMENT,
    usuario_id INT NOT NULL,
    area_id INT NOT NULL,
    es_responsable BOOLEAN DEFAULT FALSE,
    fecha_asignacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    FOREIGN KEY (area_id) REFERENCES areas(id) ON DELETE CASCADE,
    UNIQUE KEY unique_usuario_area (usuario_id, area_id)
);

-- ============================================================================
-- GESTIÓN DE EQUIPOS
-- ============================================================================

-- Tabla principal de equipos
CREATE TABLE equipos (
    id INT PRIMARY KEY AUTO_INCREMENT,
    codigo VARCHAR(50) NOT NULL UNIQUE,
    nombre VARCHAR(200) NOT NULL,
    descripcion TEXT,
    tipo_equipo_id INT NOT NULL,
    fabricante_id INT,
    modelo VARCHAR(100),
    numero_serie VARCHAR(100),
    año_fabricacion YEAR,
    fecha_compra DATE,
    fecha_instalacion DATE,
    fecha_puesta_marcha DATE,
    ubicacion_id INT,
    area_id INT NOT NULL,
    estado ENUM('operativo', 'fuera_servicio', 'mantenimiento', 'reparacion', 'baja') DEFAULT 'operativo',
    criticidad ENUM('baja', 'media', 'alta', 'critica') DEFAULT 'media',
    valor_compra DECIMAL(15,2),
    vida_util_años INT,
    responsable_id INT,
    imagen_url VARCHAR(500),
    codigo_barras VARCHAR(100),
    codigo_qr TEXT,
    especificaciones_tecnicas JSON,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (tipo_equipo_id) REFERENCES tipos_equipo(id),
    FOREIGN KEY (fabricante_id) REFERENCES fabricantes(id),
    FOREIGN KEY (ubicacion_id) REFERENCES ubicaciones(id),
    FOREIGN KEY (area_id) REFERENCES areas(id),
    FOREIGN KEY (responsable_id) REFERENCES usuarios(id)
);

-- ============================================================================
-- ESTADOS Y TIPOS DE ÓRDENES DE TRABAJO
-- ============================================================================

-- Tabla de estados de orden
CREATE TABLE estados_orden (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(50) NOT NULL UNIQUE,
    descripcion TEXT,
    color VARCHAR(7) DEFAULT '#808080', -- Color hex para UI
    es_inicial BOOLEAN DEFAULT FALSE,
    es_final BOOLEAN DEFAULT FALSE,
    orden_visualizacion INT DEFAULT 0,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Tabla de tipos de orden
CREATE TABLE tipos_orden (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(50) NOT NULL UNIQUE,
    descripcion TEXT,
    prefijo VARCHAR(10),
    color VARCHAR(7) DEFAULT '#007bff',
    requiere_aprobacion BOOLEAN DEFAULT FALSE,
    es_preventivo BOOLEAN DEFAULT FALSE,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================================================
-- ÓRDENES DE TRABAJO
-- ============================================================================

-- Tabla principal de órdenes de trabajo
CREATE TABLE ordenes_trabajo (
    id INT PRIMARY KEY AUTO_INCREMENT,
    numero VARCHAR(50) NOT NULL UNIQUE,
    titulo VARCHAR(200) NOT NULL,
    descripcion TEXT NOT NULL,
    tipo_orden_id INT NOT NULL,
    equipo_id INT NOT NULL,
    prioridad ENUM('baja', 'media', 'alta', 'urgente', 'critica') DEFAULT 'media',
    estado_id INT NOT NULL,
    solicitado_por INT NOT NULL,
    asignado_a INT,
    supervisor_id INT,
    fecha_solicitud TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_programada DATE,
    fecha_inicio TIMESTAMP NULL,
    fecha_fin TIMESTAMP NULL,
    tiempo_estimado INT, -- en minutos
    tiempo_real INT, -- en minutos
    costo_estimado DECIMAL(15,2),
    costo_real DECIMAL(15,2),
    observaciones TEXT,
    solucion TEXT,
    requiere_parada BOOLEAN DEFAULT FALSE,
    plan_mantenimiento_id INT NULL,
    orden_padre_id INT NULL, -- Para órdenes derivadas
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (tipo_orden_id) REFERENCES tipos_orden(id),
    FOREIGN KEY (equipo_id) REFERENCES equipos(id),
    FOREIGN KEY (estado_id) REFERENCES estados_orden(id),
    FOREIGN KEY (solicitado_por) REFERENCES usuarios(id),
    FOREIGN KEY (asignado_a) REFERENCES usuarios(id),
    FOREIGN KEY (supervisor_id) REFERENCES usuarios(id),
    FOREIGN KEY (orden_padre_id) REFERENCES ordenes_trabajo(id)
);

-- Tabla de tareas dentro de las órdenes de trabajo
CREATE TABLE tareas (
    id INT PRIMARY KEY AUTO_INCREMENT,
    orden_trabajo_id INT NOT NULL,
    numero_tarea INT NOT NULL,
    descripcion TEXT NOT NULL,
    asignado_a INT,
    estado ENUM('pendiente', 'en_proceso', 'completada', 'cancelada') DEFAULT 'pendiente',
    fecha_inicio TIMESTAMP NULL,
    fecha_fin TIMESTAMP NULL,
    tiempo_estimado INT, -- en minutos
    tiempo_real INT, -- en minutos
    observaciones TEXT,
    orden_ejecucion INT DEFAULT 1,
    es_critica BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (orden_trabajo_id) REFERENCES ordenes_trabajo(id) ON DELETE CASCADE,
    FOREIGN KEY (asignado_a) REFERENCES usuarios(id),
    UNIQUE KEY unique_orden_numero_tarea (orden_trabajo_id, numero_tarea)
);

-- ============================================================================
-- MANTENIMIENTO PREVENTIVO
-- ============================================================================

-- Tabla de frecuencias
CREATE TABLE frecuencias (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(50) NOT NULL UNIQUE,
    descripcion TEXT,
    tipo ENUM('tiempo', 'uso', 'condicional') NOT NULL,
    intervalo_valor INT NOT NULL,
    intervalo_unidad ENUM('dias', 'semanas', 'meses', 'años', 'horas', 'ciclos', 'kilometros') NOT NULL,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Tabla de planes de mantenimiento
CREATE TABLE planes_mantenimiento (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(200) NOT NULL,
    descripcion TEXT,
    equipo_id INT NOT NULL,
    tipo_orden_id INT NOT NULL,
    frecuencia_id INT NOT NULL,
    responsable_id INT,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE,
    activo BOOLEAN DEFAULT TRUE,
    proximo_mantenimiento DATE,
    ultimo_mantenimiento DATE,
    tiempo_estimado INT, -- en minutos
    instrucciones TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (equipo_id) REFERENCES equipos(id),
    FOREIGN KEY (tipo_orden_id) REFERENCES tipos_orden(id),
    FOREIGN KEY (frecuencia_id) REFERENCES frecuencias(id),
    FOREIGN KEY (responsable_id) REFERENCES usuarios(id)
);

-- Tabla de checklist para mantenimiento preventivo
CREATE TABLE checklist_tareas (
    id INT PRIMARY KEY AUTO_INCREMENT,
    plan_mantenimiento_id INT NOT NULL,
    descripcion TEXT NOT NULL,
    es_obligatoria BOOLEAN DEFAULT TRUE,
    orden_ejecucion INT DEFAULT 1,
    tiempo_estimado INT, -- en minutos
    herramientas_requeridas TEXT,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (plan_mantenimiento_id) REFERENCES planes_mantenimiento(id) ON DELETE CASCADE
);

-- ============================================================================
-- HISTORIAL Y EVENTOS DE EQUIPOS
-- ============================================================================

-- Tabla de historial de mantenimiento
CREATE TABLE historial_mantenimiento (
    id INT PRIMARY KEY AUTO_INCREMENT,
    equipo_id INT NOT NULL,
    orden_trabajo_id INT,
    tipo_evento ENUM('mantenimiento', 'reparacion', 'inspeccion', 'calibracion', 'modificacion', 'falla') NOT NULL,
    descripcion TEXT NOT NULL,
    fecha_evento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    realizado_por INT NOT NULL,
    costo DECIMAL(15,2),
    tiempo_parada INT, -- en minutos
    observaciones TEXT,
    archivos_adjuntos JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (equipo_id) REFERENCES equipos(id),
    FOREIGN KEY (orden_trabajo_id) REFERENCES ordenes_trabajo(id),
    FOREIGN KEY (realizado_por) REFERENCES usuarios(id)
);

-- Tabla de eventos de equipo (para seguimiento de estado)
CREATE TABLE eventos_equipo (
    id INT PRIMARY KEY AUTO_INCREMENT,
    equipo_id INT NOT NULL,
    tipo_evento ENUM('puesta_marcha', 'parada', 'falla', 'reparacion', 'inspeccion', 'cambio_ubicacion', 'baja') NOT NULL,
    descripcion TEXT,
    fecha_evento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    registrado_por INT NOT NULL,
    orden_trabajo_id INT,
    datos_adicionales JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (equipo_id) REFERENCES equipos(id),
    FOREIGN KEY (registrado_por) REFERENCES usuarios(id),
    FOREIGN KEY (orden_trabajo_id) REFERENCES ordenes_trabajo(id)
);

-- ============================================================================
-- REPUESTOS Y LOGÍSTICA
-- ============================================================================

-- Tabla de repuestos
CREATE TABLE repuestos (
    id INT PRIMARY KEY AUTO_INCREMENT,
    codigo VARCHAR(50) NOT NULL UNIQUE,
    nombre VARCHAR(200) NOT NULL,
    descripcion TEXT,
    fabricante_id INT,
    numero_parte VARCHAR(100),
    categoria VARCHAR(100),
    unidad_medida VARCHAR(20) DEFAULT 'unidad',
    precio_unitario DECIMAL(15,2),
    stock_actual INT DEFAULT 0,
    stock_minimo INT DEFAULT 0,
    stock_maximo INT DEFAULT 0,
    ubicacion_almacen VARCHAR(100),
    proveedor_principal VARCHAR(200),
    tiempo_entrega_dias INT,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (fabricante_id) REFERENCES fabricantes(id)
);

-- Tabla de movimientos de stock
CREATE TABLE movimientos_stock (
    id INT PRIMARY KEY AUTO_INCREMENT,
    repuesto_id INT NOT NULL,
    tipo_movimiento ENUM('entrada', 'salida', 'ajuste', 'transferencia') NOT NULL,
    cantidad INT NOT NULL,
    precio_unitario DECIMAL(15,2),
    motivo VARCHAR(200),
    orden_trabajo_id INT,
    realizado_por INT NOT NULL,
    fecha_movimiento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    stock_anterior INT NOT NULL,
    stock_nuevo INT NOT NULL,
    observaciones TEXT,
    documento_referencia VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (repuesto_id) REFERENCES repuestos(id),
    FOREIGN KEY (orden_trabajo_id) REFERENCES ordenes_trabajo(id),
    FOREIGN KEY (realizado_por) REFERENCES usuarios(id)
);

-- Tabla de solicitudes de repuestos
CREATE TABLE solicitudes_repuestos (
    id INT PRIMARY KEY AUTO_INCREMENT,
    numero VARCHAR(50) NOT NULL UNIQUE,
    solicitado_por INT NOT NULL,
    fecha_solicitud TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_necesaria DATE,
    estado ENUM('pendiente', 'aprobada', 'rechazada', 'entregada', 'cancelada') DEFAULT 'pendiente',
    orden_trabajo_id INT,
    observaciones TEXT,
    aprobado_por INT,
    fecha_aprobacion TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (solicitado_por) REFERENCES usuarios(id),
    FOREIGN KEY (orden_trabajo_id) REFERENCES ordenes_trabajo(id),
    FOREIGN KEY (aprobado_por) REFERENCES usuarios(id)
);

-- Tabla de detalles de solicitudes de repuestos
CREATE TABLE detalle_solicitud_repuestos (
    id INT PRIMARY KEY AUTO_INCREMENT,
    solicitud_id INT NOT NULL,
    repuesto_id INT NOT NULL,
    cantidad_solicitada INT NOT NULL,
    cantidad_aprobada INT DEFAULT 0,
    cantidad_entregada INT DEFAULT 0,
    observaciones TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (solicitud_id) REFERENCES solicitudes_repuestos(id) ON DELETE CASCADE,
    FOREIGN KEY (repuesto_id) REFERENCES repuestos(id)
);

-- ============================================================================
-- INVENTARIO Y MOVIMIENTOS
-- ============================================================================

-- Tabla de inventario (para repuestos en equipos)
CREATE TABLE inventario (
    id INT PRIMARY KEY AUTO_INCREMENT,
    equipo_id INT,
    repuesto_id INT NOT NULL,
    cantidad INT NOT NULL,
    fecha_instalacion DATE,
    vida_util_estimada INT, -- en días
    proximo_cambio DATE,
    observaciones TEXT,
    instalado_por INT,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (equipo_id) REFERENCES equipos(id),
    FOREIGN KEY (repuesto_id) REFERENCES repuestos(id),
    FOREIGN KEY (instalado_por) REFERENCES usuarios(id)
);

-- ============================================================================
-- NOTIFICACIONES Y ALERTAS
-- ============================================================================

-- Tabla de tipos de alerta
CREATE TABLE tipos_alerta (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    descripcion TEXT,
    icono VARCHAR(50),
    color VARCHAR(7) DEFAULT '#ffc107',
    prioridad ENUM('baja', 'media', 'alta', 'critica') DEFAULT 'media',
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Tabla de notificaciones
CREATE TABLE notificaciones (
    id INT PRIMARY KEY AUTO_INCREMENT,
    titulo VARCHAR(200) NOT NULL,
    mensaje TEXT NOT NULL,
    tipo_alerta_id INT NOT NULL,
    usuario_id INT NOT NULL,
    equipo_id INT,
    orden_trabajo_id INT,
    leida BOOLEAN DEFAULT FALSE,
    fecha_leida TIMESTAMP NULL,
    fecha_vencimiento TIMESTAMP NULL,
    metadatos JSON, -- Datos adicionales específicos por tipo
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tipo_alerta_id) REFERENCES tipos_alerta(id),
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
    FOREIGN KEY (equipo_id) REFERENCES equipos(id),
    FOREIGN KEY (orden_trabajo_id) REFERENCES ordenes_trabajo(id)
);

-- ============================================================================
-- COSTOS Y PRESUPUESTOS
-- ============================================================================

-- Tabla de costos de mantenimiento
CREATE TABLE costos_mantenimiento (
    id INT PRIMARY KEY AUTO_INCREMENT,
    orden_trabajo_id INT NOT NULL,
    tipo_costo ENUM('mano_obra', 'materiales', 'servicios_externos', 'otros') NOT NULL,
    descripcion VARCHAR(200) NOT NULL,
    cantidad DECIMAL(10,2) DEFAULT 1,
    precio_unitario DECIMAL(15,2) NOT NULL,
    total DECIMAL(15,2) NOT NULL,
    proveedor VARCHAR(200),
    fecha_costo DATE DEFAULT (CURRENT_DATE),
    observaciones TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (orden_trabajo_id) REFERENCES ordenes_trabajo(id) ON DELETE CASCADE
);

-- Tabla para costos de mano de obra
CREATE TABLE costos_mano_obra (
    id INT PRIMARY KEY AUTO_INCREMENT,
    orden_trabajo_id INT NOT NULL,
    usuario_id INT NOT NULL,
    horas_trabajadas DECIMAL(5,2) NOT NULL,
    tarifa_hora DECIMAL(10,2) NOT NULL,
    costo_total DECIMAL(15,2) NOT NULL,
    fecha_trabajo DATE DEFAULT (CURRENT_DATE),
    descripcion_trabajo TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (orden_trabajo_id) REFERENCES ordenes_trabajo(id) ON DELETE CASCADE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
);

-- Tabla para materiales utilizados
CREATE TABLE materiales_utilizados (
    id INT PRIMARY KEY AUTO_INCREMENT,
    orden_trabajo_id INT NOT NULL,
    repuesto_id INT,
    descripcion VARCHAR(200) NOT NULL,
    cantidad DECIMAL(10,2) NOT NULL,
    precio_unitario DECIMAL(15,2),
    costo_total DECIMAL(15,2),
    es_repuesto BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (orden_trabajo_id) REFERENCES ordenes_trabajo(id) ON DELETE CASCADE,
    FOREIGN KEY (repuesto_id) REFERENCES repuestos(id)
);

-- ============================================================================
-- ÍNDICES PARA OPTIMIZAR CONSULTAS
-- ============================================================================

-- Índices para equipos
CREATE INDEX idx_equipos_codigo ON equipos(codigo);
CREATE INDEX idx_equipos_area ON equipos(area_id);
CREATE INDEX idx_equipos_ubicacion ON equipos(ubicacion_id);
CREATE INDEX idx_equipos_estado ON equipos(estado);
CREATE INDEX idx_equipos_tipo ON equipos(tipo_equipo_id);

-- Índices para órdenes de trabajo
CREATE INDEX idx_ordenes_numero ON ordenes_trabajo(numero);
CREATE INDEX idx_ordenes_equipo ON ordenes_trabajo(equipo_id);
CREATE INDEX idx_ordenes_estado ON ordenes_trabajo(estado_id);
CREATE INDEX idx_ordenes_asignado ON ordenes_trabajo(asignado_a);
CREATE INDEX idx_ordenes_fecha_programada ON ordenes_trabajo(fecha_programada);
CREATE INDEX idx_ordenes_prioridad ON ordenes_trabajo(prioridad);

-- Índices para repuestos
CREATE INDEX idx_repuestos_codigo ON repuestos(codigo);
CREATE INDEX idx_repuestos_categoria ON repuestos(categoria);
CREATE INDEX idx_repuestos_stock ON repuestos(stock_actual);

-- Índices para movimientos
CREATE INDEX idx_movimientos_repuesto ON movimientos_stock(repuesto_id);
CREATE INDEX idx_movimientos_fecha ON movimientos_stock(fecha_movimiento);
CREATE INDEX idx_movimientos_orden ON movimientos_stock(orden_trabajo_id);

-- Índices para notificaciones
CREATE INDEX idx_notificaciones_usuario ON notificaciones(usuario_id);
CREATE INDEX idx_notificaciones_leida ON notificaciones(leida);
CREATE INDEX idx_notificaciones_fecha ON notificaciones(created_at);

-- Índices para historial
CREATE INDEX idx_historial_equipo ON historial_mantenimiento(equipo_id);
CREATE INDEX idx_historial_fecha ON historial_mantenimiento(fecha_evento);
CREATE INDEX idx_eventos_equipo ON eventos_equipo(equipo_id);
CREATE INDEX idx_eventos_fecha ON eventos_equipo(fecha_evento);