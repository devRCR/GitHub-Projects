-- Script de datos iniciales para CMMS IPEN
-- Ejecutar después de crear las tablas

USE cmms;

-- ============================================================================
-- DATOS INICIALES - CONFIGURACIÓN BÁSICA
-- ============================================================================

-- Estados de orden básicos
INSERT INTO estados_orden (nombre, descripcion, color, es_inicial, es_final, orden_visualizacion) VALUES
('Pendiente', 'Orden creada, pendiente de asignación', '#ffc107', TRUE, FALSE, 1),
('Asignada', 'Orden asignada a un técnico', '#17a2b8', FALSE, FALSE, 2),
('En Proceso', 'Trabajo en ejecución', '#007bff', FALSE, FALSE, 3),
('En Pausa', 'Trabajo pausado temporalmente', '#fd7e14', FALSE, FALSE, 4),
('Completada', 'Trabajo terminado exitosamente', '#28a745', FALSE, TRUE, 5),
('Cancelada', 'Orden cancelada', '#dc3545', FALSE, TRUE, 6),
('Rechazada', 'Orden rechazada por el técnico', '#6c757d', FALSE, TRUE, 7);

-- Tipos de orden básicos
INSERT INTO tipos_orden (nombre, descripcion, prefijo, color, requiere_aprobacion, es_preventivo) VALUES
('Mantenimiento Preventivo', 'Mantenimiento programado y preventivo', 'MP', '#28a745', FALSE, TRUE),
('Mantenimiento Correctivo', 'Reparación de fallas o averías', 'MC', '#dc3545', FALSE, FALSE),
('Inspección', 'Revisión y diagnóstico de equipos', 'INS', '#17a2b8', FALSE, FALSE),
('Calibración', 'Calibración de instrumentos y equipos', 'CAL', '#6f42c1', TRUE, FALSE),
('Modificación', 'Modificaciones o mejoras en equipos', 'MOD', '#fd7e14', TRUE, FALSE),
('Emergencia', 'Atención de emergencias y fallas críticas', 'EMG', '#dc3545', FALSE, FALSE),
('Limpieza', 'Limpieza especializada de equipos', 'LMP', '#20c997', FALSE, FALSE);

-- Tipos de equipo básicos
INSERT INTO tipos_equipo (nombre, descripcion, prefijo_codigo) VALUES
('Bomba', 'Bombas centrifugas, de desplazamiento positivo, etc.', 'BOM'),
('Motor Eléctrico', 'Motores eléctricos de inducción, síncronos, etc.', 'MOT'),
('Válvula', 'Válvulas de control, seguridad, alivio, etc.', 'VAL'),
('Intercambiador de Calor', 'Intercambiadores de calor, condensadores, etc.', 'IC'),
('Compresor', 'Compresores de aire, refrigeración, etc.', 'COM'),
('Generador', 'Generadores eléctricos y plantas eléctricas', 'GEN'),
('Transformador', 'Transformadores eléctricos', 'TRA'),
('Tablero Eléctrico', 'Tableros de control y distribución eléctrica', 'TAB'),
('Instrumento', 'Instrumentos de medición y control', 'INS'),
('Tanque', 'Tanques de almacenamiento y recipientes', 'TAN'),
('Sistema HVAC', 'Sistemas de climatización', 'HVAC'),
('Equipo de Laboratorio', 'Equipos especializados de laboratorio', 'LAB');

-- Roles básicos del sistema
INSERT INTO roles (nombre, descripcion, permisos) VALUES
('Administrador', 'Acceso total al sistema', JSON_OBJECT(
    'usuarios', JSON_ARRAY('crear', 'leer', 'actualizar', 'eliminar'),
    'equipos', JSON_ARRAY('crear', 'leer', 'actualizar', 'eliminar'),
    'ordenes', JSON_ARRAY('crear', 'leer', 'actualizar', 'eliminar', 'aprobar'),
    'repuestos', JSON_ARRAY('crear', 'leer', 'actualizar', 'eliminar'),
    'reportes', JSON_ARRAY('leer', 'exportar'),
    'configuracion', JSON_ARRAY('leer', 'actualizar')
)),
('Supervisor', 'Supervisión de mantenimiento', JSON_OBJECT(
    'equipos', JSON_ARRAY('leer', 'actualizar'),
    'ordenes', JSON_ARRAY('crear', 'leer', 'actualizar', 'aprobar'),
    'repuestos', JSON_ARRAY('leer', 'solicitar'),
    'reportes', JSON_ARRAY('leer', 'exportar')
)),
('Técnico', 'Ejecución de trabajos de mantenimiento', JSON_OBJECT(
    'equipos', JSON_ARRAY('leer'),
    'ordenes', JSON_ARRAY('leer', 'actualizar'),
    'repuestos', JSON_ARRAY('leer', 'solicitar'),
    'reportes', JSON_ARRAY('leer')
)),
('Solicitante', 'Creación de solicitudes de trabajo', JSON_OBJECT(
    'equipos', JSON_ARRAY('leer'),
    'ordenes', JSON_ARRAY('crear', 'leer'),
    'reportes', JSON_ARRAY('leer')
)),
('Almacenista', 'Gestión de inventario y repuestos', JSON_OBJECT(
    'repuestos', JSON_ARRAY('crear', 'leer', 'actualizar', 'eliminar'),
    'movimientos', JSON_ARRAY('crear', 'leer'),
    'solicitudes', JSON_ARRAY('leer', 'aprobar'),
    'reportes', JSON_ARRAY('leer')
));

-- Frecuencias básicas para mantenimiento preventivo
INSERT INTO frecuencias (nombre, descripcion, tipo, intervalo_valor, intervalo_unidad) VALUES
('Diaria', 'Cada día', 'tiempo', 1, 'dias'),
('Semanal', 'Cada semana', 'tiempo', 1, 'semanas'),
('Quincenal', 'Cada 15 días', 'tiempo', 15, 'dias'),
('Mensual', 'Cada mes', 'tiempo', 1, 'meses'),
('Bimestral', 'Cada 2 meses', 'tiempo', 2, 'meses'),
('Trimestral', 'Cada 3 meses', 'tiempo', 3, 'meses'),
('Semestral', 'Cada 6 meses', 'tiempo', 6, 'meses'),
('Anual', 'Cada año', 'tiempo', 1, 'años'),
('100 Horas', 'Cada 100 horas de operación', 'uso', 100, 'horas'),
('500 Horas', 'Cada 500 horas de operación', 'uso', 500, 'horas'),
('1000 Horas', 'Cada 1000 horas de operación', 'uso', 1000, 'horas'),
('Por Condición', 'Basado en condiciones específicas', 'condicional', 1, 'meses');

-- Tipos de alerta básicos
INSERT INTO tipos_alerta (nombre, descripcion, icono, color, prioridad) VALUES
('Mantenimiento Vencido', 'Mantenimiento preventivo vencido', 'calendar-times', '#dc3545', 'alta'),
('Mantenimiento Próximo', 'Mantenimiento preventivo próximo a vencer', 'calendar-check', '#ffc107', 'media'),
('Orden Atrasada', 'Orden de trabajo atrasada', 'clock', '#fd7e14', 'alta'),
('Stock Bajo', 'Repuesto con stock por debajo del mínimo', 'boxes', '#17a2b8', 'media'),
('Equipo Fuera de Servicio', 'Equipo no operativo', 'exclamation-triangle', '#dc3545', 'critica'),
('Falla Crítica', 'Falla que requiere atención inmediata', 'bolt', '#dc3545', 'critica'),
('Solicitud Pendiente', 'Solicitud de repuestos pendiente', 'shopping-cart', '#6c757d', 'baja'),
('Orden Completada', 'Orden de trabajo completada', 'check-circle', '#28a745', 'baja');

-- Áreas básicas para IPEN
INSERT INTO areas (nombre, descripcion, codigo) VALUES
('Mantenimiento', 'Departamento de Mantenimiento', 'MAN'),
('Operaciones', 'Área de Operaciones', 'OPE'),
('Laboratorio', 'Laboratorios de Investigación', 'LAB'),
('Administración', 'Área Administrativa', 'ADM'),
('Seguridad', 'Seguridad y Protección Radiológica', 'SEG'),
('Sistemas', 'Sistemas y Tecnología', 'SIS'),
('Reactores', 'Área de Reactores', 'REA'),
('Servicios Generales', 'Servicios Generales y Infraestructura', 'SER');

-- Ubicaciones básicas
INSERT INTO ubicaciones (nombre, codigo, tipo, area_id) VALUES
('Edificio Principal', 'EP', 'planta', NULL),
('Edificio Reactor', 'ER', 'planta', NULL),
('Laboratorio Central', 'LC', 'planta', NULL),
('Almacén General', 'AG', 'planta', NULL);

-- Fabricantes comunes en instalaciones nucleares
INSERT INTO fabricantes (nombre, contacto, email, sitio_web) VALUES
('ABB', 'Departamento Técnico', 'info@abb.com', 'www.abb.com'),
('Siemens', 'Soporte Técnico', 'support@siemens.com', 'www.siemens.com'),
('General Electric', 'Customer Service', 'service@ge.com', 'www.ge.com'),
('Schneider Electric', 'Technical Support', 'support@schneider-electric.com', 'www.schneider-electric.com'),
('Emerson', 'Technical Service', 'support@emerson.com', 'www.emerson.com'),
('Yokogawa', 'Customer Support', 'info@yokogawa.com', 'www.yokogawa.com'),
('Honeywell', 'Technical Support', 'support@honeywell.com', 'www.honeywell.com');

-- Usuario administrador por defecto (password: admin123 - CAMBIAR EN PRODUCCIÓN)
INSERT INTO usuarios (username, email, password_hash, nombre, apellidos, cargo, area_id) VALUES
('admin', 'admin@ipen.gob.pe', '$2b$12$LQv3c1yqBwlVHpPjrCeyAuwnHdiO19LR5d7EyVRBNyb7tsBuC7TCG', 'Administrador', 'Sistema', 'Administrador del Sistema', 1);

-- Asignar rol de administrador al usuario admin
INSERT INTO usuarios_roles (usuario_id, rol_id, asignado_por) VALUES
(1, 1, 1);

-- ============================================================================
-- DATOS DE EJEMPLO - EQUIPOS BÁSICOS
-- ============================================================================

-- Algunos equipos de ejemplo
INSERT INTO equipos (codigo, nombre, descripcion, tipo_equipo_id, area_id, ubicacion_id, estado, criticidad) VALUES
('BOM-001', 'Bomba Principal de Refrigeración', 'Bomba centrífuga para circuito primario de refrigeración', 1, 7, 2, 'operativo', 'critica'),
('MOT-001', 'Motor Bomba Principal', 'Motor eléctrico de la bomba principal', 2, 7, 2, 'operativo', 'critica'),
('VAL-001', 'Válvula de Control Principal', 'Válvula de control de flujo en circuito primario', 3, 7, 2, 'operativo', 'alta'),
('GEN-001', 'Generador de Emergencia', 'Generador diésel de emergencia', 6, 8, 1, 'operativo', 'critica'),
('TAB-001', 'Tablero Eléctrico Principal', 'Tablero de distribución eléctrica principal', 8, 8, 1, 'operativo', 'alta');

-- ============================================================================
-- PROCEDIMIENTOS Y FUNCIONES ÚTILES
-- ============================================================================

DELIMITER //

-- Función para generar próximo número de orden
CREATE FUNCTION generar_numero_orden(prefijo VARCHAR(10))
RETURNS VARCHAR(50)
READS SQL DATA
DETERMINISTIC
BEGIN
    DECLARE siguiente_numero INT;
    DECLARE año_actual VARCHAR(4);
    DECLARE numero_completo VARCHAR(50);
    
    SET año_actual = YEAR(NOW());
    
    SELECT COALESCE(MAX(CAST(SUBSTRING(numero, LENGTH(prefijo) + 6) AS UNSIGNED)), 0) + 1 
    INTO siguiente_numero
    FROM ordenes_trabajo 
    WHERE numero LIKE CONCAT(prefijo, '-', año_actual, '-%');
    
    SET numero_completo = CONCAT(prefijo, '-', año_actual, '-', LPAD(siguiente_numero, 4, '0'));
    
    RETURN numero_completo;
END//

-- Procedimiento para actualizar stock de repuestos
CREATE PROCEDURE actualizar_stock_repuesto(
    IN p_repuesto_id INT,
    IN p_cantidad INT,
    IN p_tipo_movimiento ENUM('entrada', 'salida', 'ajuste', 'transferencia'),
    IN p_motivo VARCHAR(200),
    IN p_usuario_id INT,
    IN p_orden_trabajo_id INT
)
BEGIN
    DECLARE v_stock_actual INT;
    DECLARE v_nuevo_stock INT;
    
    -- Obtener stock actual
    SELECT stock_actual INTO v_stock_actual
    FROM repuestos 
    WHERE id = p_repuesto_id;
    
    -- Calcular nuevo stock
    CASE p_tipo_movimiento
        WHEN 'entrada' THEN SET v_nuevo_stock = v_stock_actual + p_cantidad;
        WHEN 'salida' THEN SET v_nuevo_stock = v_stock_actual - p_cantidad;
        WHEN 'ajuste' THEN SET v_nuevo_stock = p_cantidad;
        WHEN 'transferencia' THEN SET v_nuevo_stock = v_stock_actual - p_cantidad;
    END CASE;
    
    -- Verificar que el stock no quede negativo
    IF v_nuevo_stock < 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Stock insuficiente para realizar el movimiento';
    END IF;
    
    -- Iniciar transacción
    START TRANSACTION;
    
    -- Actualizar stock en tabla de repuestos
    UPDATE repuestos 
    SET stock_actual = v_nuevo_stock,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = p_repuesto_id;
    
    -- Registrar movimiento
    INSERT INTO movimientos_stock (
        repuesto_id, tipo_movimiento, cantidad, motivo,
        realizado_por, orden_trabajo_id, stock_anterior, stock_nuevo
    ) VALUES (
        p_repuesto_id, p_tipo_movimiento, p_cantidad, p_motivo,
        p_usuario_id, p_orden_trabajo_id, v_stock_actual, v_nuevo_stock
    );
    
    COMMIT;
END//

-- Procedimiento para calcular próximo mantenimiento
CREATE PROCEDURE calcular_proximo_mantenimiento(IN p_plan_id INT)
BEGIN
    DECLARE v_frecuencia_tipo ENUM('tiempo', 'uso', 'condicional');
    DECLARE v_intervalo_valor INT;
    DECLARE v_intervalo_unidad ENUM('dias', 'semanas', 'meses', 'años', 'horas', 'ciclos', 'kilometros');
    DECLARE v_ultimo_mantenimiento DATE;
    DECLARE v_proximo_mantenimiento DATE;
    
    -- Obtener datos del plan y frecuencia
    SELECT f.tipo, f.intervalo_valor, f.intervalo_unidad, p.ultimo_mantenimiento
    INTO v_frecuencia_tipo, v_intervalo_valor, v_intervalo_unidad, v_ultimo_mantenimiento
    FROM planes_mantenimiento p
    JOIN frecuencias f ON p.frecuencia_id = f.id
    WHERE p.id = p_plan_id;
    
    -- Calcular próximo mantenimiento solo para frecuencias de tiempo
    IF v_frecuencia_tipo = 'tiempo' THEN
        CASE v_intervalo_unidad
            WHEN 'dias' THEN 
                SET v_proximo_mantenimiento = DATE_ADD(COALESCE(v_ultimo_mantenimiento, CURDATE()), INTERVAL v_intervalo_valor DAY);
            WHEN 'semanas' THEN 
                SET v_proximo_mantenimiento = DATE_ADD(COALESCE(v_ultimo_mantenimiento, CURDATE()), INTERVAL v_intervalo_valor WEEK);
            WHEN 'meses' THEN 
                SET v_proximo_mantenimiento = DATE_ADD(COALESCE(v_ultimo_mantenimiento, CURDATE()), INTERVAL v_intervalo_valor MONTH);
            WHEN 'años' THEN 
                SET v_proximo_mantenimiento = DATE_ADD(COALESCE(v_ultimo_mantenimiento, CURDATE()), INTERVAL v_intervalo_valor YEAR);
        END CASE;
        
        -- Actualizar el plan con la nueva fecha
        UPDATE planes_mantenimiento 
        SET proximo_mantenimiento = v_proximo_mantenimiento,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = p_plan_id;
    END IF;
END//

DELIMITER ;

-- ============================================================================
-- VISTAS ÚTILES PARA REPORTES
-- ============================================================================

-- Vista de órdenes con información completa
CREATE VIEW vista_ordenes_completa AS
SELECT 
    o.id,
    o.numero,
    o.titulo,
    o.descripcion,
    to.nombre AS tipo_orden,
    e.codigo AS codigo_equipo,
    e.nombre AS nombre_equipo,
    a.nombre AS area_equipo,
    eo.nombre AS estado,
    o.prioridad,
    u1.nombre AS solicitado_por,
    u2.nombre AS asignado_a,
    u3.nombre AS supervisor,
    o.fecha_solicitud,
    o.fecha_programada,
    o.fecha_inicio,
    o.fecha_fin,
    o.tiempo_estimado,
    o.tiempo_real,
    o.costo_estimado,
    o.costo_real,
    CASE 
        WHEN o.fecha_fin IS NOT NULL THEN 'Completada'
        WHEN o.fecha_programada < CURDATE() AND eo.es_final = FALSE THEN 'Atrasada'
        WHEN o.fecha_programada = CURDATE() THEN 'Hoy'
        ELSE 'En Tiempo'
    END AS estado_timing
FROM ordenes_trabajo o
JOIN tipos_orden to ON o.tipo_orden_id = to.id
JOIN equipos e ON o.equipo_id = e.id
JOIN areas a ON e.area_id = a.id
JOIN estados_orden eo ON o.estado_id = eo.id
JOIN usuarios u1 ON o.solicitado_por = u1.id
LEFT JOIN usuarios u2 ON o.asignado_a = u2.id
LEFT JOIN usuarios u3 ON o.supervisor_id = u3.id
WHERE o.activo = TRUE;

-- Vista de equipos con información de mantenimiento
CREATE VIEW vista_equipos_mantenimiento AS
SELECT 
    e.id,
    e.codigo,
    e.nombre,
    te.nombre AS tipo_equipo,
    f.nombre AS fabricante,
    a.nombre AS area,
    u.nombre AS ubicacion,
    e.estado,
    e.criticidad,
    COUNT(DISTINCT pm.id) AS planes_mantenimiento,
    COUNT(DISTINCT ot.id) AS ordenes_trabajo,
    MAX(hm.fecha_evento) AS ultimo_mantenimiento,
    MIN(pm.proximo_mantenimiento) AS proximo_mantenimiento
FROM equipos e
JOIN tipos_equipo te ON e.tipo_equipo_id = te.id
LEFT JOIN fabricantes f ON e.fabricante_id = f.id
JOIN areas a ON e.area_id = a.id
LEFT JOIN ubicaciones u ON e.ubicacion_id = u.id
LEFT JOIN planes_mantenimiento pm ON e.id = pm.equipo_id AND pm.activo = TRUE
LEFT JOIN ordenes_trabajo ot ON e.id = ot.equipo_id AND ot.activo = TRUE
LEFT JOIN historial_mantenimiento hm ON e.id = hm.equipo_id
WHERE e.activo = TRUE
GROUP BY e.id, e.codigo, e.nombre, te.nombre, f.nombre, a.nombre, u.nombre, e.estado, e.criticidad;

-- Vista de stock de repuestos
CREATE VIEW vista_stock_repuestos AS
SELECT 
    r.id,
    r.codigo,
    r.nombre,
    r.categoria,
    r.stock_actual,
    r.stock_minimo,
    r.stock_maximo,
    r.precio_unitario,
    r.stock_actual * r.precio_unitario AS valor_stock,
    CASE 
        WHEN r.stock_actual <= 0 THEN 'Sin Stock'
        WHEN r.stock_actual <= r.stock_minimo THEN 'Stock Bajo'
        WHEN r.stock_actual >= r.stock_maximo THEN 'Sobrestock'
        ELSE 'Normal'
    END AS estado_stock,
    f.nombre AS fabricante
FROM repuestos r
LEFT JOIN fabricantes f ON r.fabricante_id = f.id
WHERE r.activo = TRUE;

-- Mensaje de finalización
SELECT 'Base de datos CMMS inicializada correctamente' AS resultado;