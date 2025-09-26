"""
API REST con autenticación para CMMS IPEN
Proporciona endpoints seguros para consultar el estado del sistema
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv
from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any
import json
import bcrypt
from jose import JWTError, jwt

# Cargar variables de entorno
load_dotenv()

# Configuración JWT
SECRET_KEY = os.getenv("SECRET_KEY", "tu-clave-secreta-muy-larga-y-segura-para-jwt")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480"))  # 8 horas por defecto

# Configurar FastAPI
app = FastAPI(
    title="CMMS IPEN API",
    description="API REST segura para Sistema de Gestión de Mantenimiento del IPEN",
    version="1.0.0"
)

# Configurar seguridad
security = HTTPBearer()

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuración de base de datos
DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'database': os.getenv('DB_NAME'),
}

def get_db_connection():
    """Obtiene conexión a la base de datos"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        raise HTTPException(status_code=500, detail=f"Error de conexión BD: {str(e)}")

# Modelos Pydantic
class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    user_info: dict

class UserInfo(BaseModel):
    id: int
    username: str
    nombre: str
    apellidos: str
    cargo: str
    area: Optional[str]
    roles: List[str]

def serialize_datetime(obj):
    """Serializa objetos datetime para JSON"""
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    raise TypeError(f"Objeto {obj} no es serializable")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica si una contraseña coincide con el hash"""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Crea un token JWT"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_user_from_db(username: str):
    """Obtiene un usuario de la base de datos"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT 
                u.id, u.username, u.password_hash, u.nombre, u.apellidos,
                u.cargo, u.activo,
                a.nombre as area,
                GROUP_CONCAT(r.nombre) as roles
            FROM usuarios u
            LEFT JOIN areas a ON u.area_id = a.id
            LEFT JOIN usuarios_roles ur ON u.id = ur.usuario_id AND ur.activo = TRUE
            LEFT JOIN roles r ON ur.rol_id = r.id AND r.activo = TRUE
            WHERE u.username = %s AND u.activo = TRUE
            GROUP BY u.id
        """, (username,))
        
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Obtiene el usuario actual del token JWT"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = get_user_from_db(username)
    if user is None:
        raise credentials_exception
    
    return user

@app.post("/login", response_model=TokenResponse)
async def login(login_data: LoginRequest):
    """Endpoint de autenticación"""
    user = get_user_from_db(login_data.username)
    
    if not user or not verify_password(login_data.password, user['password_hash']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Crear token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user['username']}, expires_delta=access_token_expires
    )
    
    # Información del usuario
    user_info = {
        "id": user['id'],
        "username": user['username'],
        "nombre": user['nombre'],
        "apellidos": user['apellidos'],
        "cargo": user['cargo'],
        "area": user['area'],
        "roles": user['roles'].split(',') if user['roles'] else []
    }
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # en segundos
        "user_info": user_info
    }

@app.get("/")
async def root():
    """Endpoint raíz - información de la API"""
    return {
        "message": "CMMS IPEN API",
        "version": "1.0.0",
        "status": "operational",
        "authentication": "required",
        "endpoints": {
            "login": "/login",
            "dashboard": "/dashboard",
            "equipos": "/equipos",
            "ordenes": "/ordenes-trabajo", 
            "mantenimiento": "/mantenimiento",
            "inventario": "/inventario",
            "usuarios": "/usuarios",
            "alertas": "/alertas"
        }
    }

@app.get("/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Obtiene información del usuario actual"""
    return {
        "id": current_user['id'],
        "username": current_user['username'],
        "nombre": current_user['nombre'],
        "apellidos": current_user['apellidos'],
        "cargo": current_user['cargo'],
        "area": current_user['area'],
        "roles": current_user['roles'].split(',') if current_user['roles'] else []
    }

@app.get("/health")
async def health_check():
    """Verificación de salud del sistema"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        connection.close()
        
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.get("/dashboard")
async def get_dashboard(current_user: dict = Depends(get_current_user)):
    """Dashboard principal con métricas del sistema"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        # Equipos por estado
        cursor.execute("""
            SELECT estado, COUNT(*) as cantidad
            FROM equipos 
            WHERE activo = TRUE
            GROUP BY estado
        """)
        equipos_por_estado = cursor.fetchall()
        
        # Órdenes por estado
        cursor.execute("""
            SELECT eo.nombre as estado, COUNT(ot.id) as cantidad
            FROM estados_orden eo
            LEFT JOIN ordenes_trabajo ot ON eo.id = ot.estado_id AND ot.activo = TRUE
            GROUP BY eo.id, eo.nombre
            ORDER BY eo.orden_visualizacion
        """)
        ordenes_por_estado = cursor.fetchall()
        
        # Estadísticas de inventario
        cursor.execute("""
            SELECT 
                COUNT(*) as total_repuestos,
                SUM(CASE WHEN stock_actual <= stock_minimo THEN 1 ELSE 0 END) as stock_critico,
                COALESCE(SUM(stock_actual * precio_unitario), 0) as valor_inventario
            FROM repuestos 
            WHERE activo = TRUE
        """)
        stats_inventario = cursor.fetchone()
        
        # Mantenimientos vencidos
        cursor.execute("""
            SELECT COUNT(*) as vencidos
            FROM planes_mantenimiento 
            WHERE activo = TRUE AND proximo_mantenimiento <= CURDATE()
        """)
        mantenimientos_vencidos = cursor.fetchone()['vencidos']
        
        # Total usuarios
        cursor.execute("SELECT COUNT(*) as total FROM usuarios WHERE activo = TRUE")
        total_usuarios = cursor.fetchone()['total']
        
        dashboard_data = {
            "resumen": {
                "total_equipos": sum(item['cantidad'] for item in equipos_por_estado),
                "total_ordenes": sum(item['cantidad'] for item in ordenes_por_estado),
                "total_usuarios": total_usuarios,
                "mantenimientos_vencidos": mantenimientos_vencidos
            },
            "equipos_por_estado": equipos_por_estado,
            "ordenes_por_estado": ordenes_por_estado,
            "inventario": {
                "total_repuestos": stats_inventario['total_repuestos'],
                "stock_critico": stats_inventario['stock_critico'],
                "valor_inventario": float(stats_inventario['valor_inventario'])
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return dashboard_data
        
    finally:
        cursor.close()
        connection.close()

@app.get("/equipos")
async def get_equipos(limite: int = 50, offset: int = 0, estado: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    """Lista equipos con filtros opcionales"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        where_clause = "WHERE e.activo = TRUE"
        params = []
        
        if estado:
            where_clause += " AND e.estado = %s"
            params.append(estado)
        
        query = f"""
            SELECT 
                e.id, e.codigo, e.nombre, e.descripcion,
                e.estado, e.criticidad,
                te.nombre as tipo_equipo,
                f.nombre as fabricante,
                a.nombre as area,
                u.nombre as ubicacion,
                e.created_at
            FROM equipos e
            JOIN tipos_equipo te ON e.tipo_equipo_id = te.id
            LEFT JOIN fabricantes f ON e.fabricante_id = f.id
            JOIN areas a ON e.area_id = a.id
            LEFT JOIN ubicaciones u ON e.ubicacion_id = u.id
            {where_clause}
            ORDER BY e.created_at DESC
            LIMIT %s OFFSET %s
        """
        
        params.extend([limite, offset])
        cursor.execute(query, params)
        equipos = cursor.fetchall()
        
        # Convertir datetime a string
        for equipo in equipos:
            if equipo['created_at']:
                equipo['created_at'] = equipo['created_at'].isoformat()
        
        return {
            "equipos": equipos,
            "total": len(equipos),
            "limite": limite,
            "offset": offset
        }
        
    finally:
        cursor.close()
        connection.close()

@app.get("/ordenes-trabajo")
async def get_ordenes_trabajo(limite: int = 50, offset: int = 0, estado_id: Optional[int] = None, current_user: dict = Depends(get_current_user)):
    """Lista órdenes de trabajo con filtros opcionales"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        where_clause = "WHERE ot.activo = TRUE"
        params = []
        
        if estado_id:
            where_clause += " AND ot.estado_id = %s"
            params.append(estado_id)
        
        query = f"""
            SELECT 
                ot.id, ot.numero, ot.titulo, ot.descripcion,
                ot.prioridad, ot.fecha_solicitud, ot.fecha_programada,
                ot.fecha_inicio, ot.fecha_fin,
                eo.nombre as estado,
                to_orden.nombre as tipo_orden,
                e.codigo as codigo_equipo,
                e.nombre as nombre_equipo,
                u1.nombre as solicitado_por,
                u2.nombre as asignado_a
            FROM ordenes_trabajo ot
            JOIN estados_orden eo ON ot.estado_id = eo.id
            JOIN tipos_orden to_orden ON ot.tipo_orden_id = to_orden.id
            JOIN equipos e ON ot.equipo_id = e.id
            JOIN usuarios u1 ON ot.solicitado_por = u1.id
            LEFT JOIN usuarios u2 ON ot.asignado_a = u2.id
            {where_clause}
            ORDER BY ot.created_at DESC
            LIMIT %s OFFSET %s
        """
        
        params.extend([limite, offset])
        cursor.execute(query, params)
        ordenes = cursor.fetchall()
        
        # Convertir datetime a string
        for orden in ordenes:
            for field in ['fecha_solicitud', 'fecha_programada', 'fecha_inicio', 'fecha_fin']:
                if orden[field]:
                    orden[field] = orden[field].isoformat()
        
        return {
            "ordenes": ordenes,
            "total": len(ordenes),
            "limite": limite,
            "offset": offset
        }
        
    finally:
        cursor.close()
        connection.close()

@app.get("/mantenimiento/planes")
async def get_planes_mantenimiento(limite: int = 50, current_user: dict = Depends(get_current_user)):
    """Lista planes de mantenimiento"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT 
                pm.id, pm.nombre, pm.descripcion,
                pm.fecha_inicio, pm.proximo_mantenimiento,
                pm.ultimo_mantenimiento,
                e.codigo as codigo_equipo,
                e.nombre as nombre_equipo,
                f.nombre as frecuencia,
                u.nombre as responsable
            FROM planes_mantenimiento pm
            JOIN equipos e ON pm.equipo_id = e.id
            JOIN frecuencias f ON pm.frecuencia_id = f.id
            LEFT JOIN usuarios u ON pm.responsable_id = u.id
            WHERE pm.activo = TRUE
            ORDER BY pm.proximo_mantenimiento ASC
            LIMIT %s
        """, (limite,))
        
        planes = cursor.fetchall()
        
        # Convertir dates a string
        for plan in planes:
            for field in ['fecha_inicio', 'proximo_mantenimiento', 'ultimo_mantenimiento']:
                if plan[field]:
                    plan[field] = plan[field].isoformat()
        
        return {"planes": planes}
        
    finally:
        cursor.close()
        connection.close()

@app.get("/inventario/repuestos")
async def get_repuestos(limite: int = 50, stock_critico: bool = False, current_user: dict = Depends(get_current_user)):
    """Lista repuestos con filtro de stock crítico opcional"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        where_clause = "WHERE r.activo = TRUE"
        
        if stock_critico:
            where_clause += " AND r.stock_actual <= r.stock_minimo AND r.stock_minimo > 0"
        
        cursor.execute(f"""
            SELECT 
                r.id, r.codigo, r.nombre, r.descripcion,
                r.stock_actual, r.stock_minimo, r.stock_maximo,
                r.precio_unitario, r.categoria,
                f.nombre as fabricante,
                (r.stock_actual * r.precio_unitario) as valor_stock,
                CASE 
                    WHEN r.stock_actual <= 0 THEN 'sin_stock'
                    WHEN r.stock_actual <= r.stock_minimo THEN 'critico'
                    WHEN r.stock_actual >= r.stock_maximo THEN 'exceso'
                    ELSE 'normal'
                END as estado_stock
            FROM repuestos r
            LEFT JOIN fabricantes f ON r.fabricante_id = f.id
            {where_clause}
            ORDER BY r.stock_actual ASC, r.nombre
            LIMIT %s
        """, (limite,))
        
        repuestos = cursor.fetchall()
        
        # Convertir Decimal a float
        for repuesto in repuestos:
            if repuesto['precio_unitario']:
                repuesto['precio_unitario'] = float(repuesto['precio_unitario'])
            if repuesto['valor_stock']:
                repuesto['valor_stock'] = float(repuesto['valor_stock'])
        
        return {"repuestos": repuestos}
        
    finally:
        cursor.close()
        connection.close()

@app.get("/alertas")
async def get_alertas(current_user: dict = Depends(get_current_user)):
    """Obtiene alertas del sistema"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        alertas = []
        
        # Mantenimientos vencidos
        cursor.execute("""
            SELECT 
                e.codigo, e.nombre as nombre_equipo,
                pm.nombre as plan_mantenimiento,
                pm.proximo_mantenimiento,
                DATEDIFF(CURDATE(), pm.proximo_mantenimiento) as dias_vencido
            FROM planes_mantenimiento pm
            JOIN equipos e ON pm.equipo_id = e.id
            WHERE pm.activo = TRUE 
            AND pm.proximo_mantenimiento <= CURDATE()
            ORDER BY pm.proximo_mantenimiento
        """)
        
        for row in cursor.fetchall():
            alertas.append({
                "tipo": "mantenimiento_vencido",
                "prioridad": "alta",
                "titulo": f"Mantenimiento vencido: {row['codigo']}",
                "descripcion": f"{row['plan_mantenimiento']} vencido hace {row['dias_vencido']} días",
                "equipo": row['codigo'],
                "fecha_vencimiento": row['proximo_mantenimiento'].isoformat() if row['proximo_mantenimiento'] else None
            })
        
        # Stock crítico
        cursor.execute("""
            SELECT codigo, nombre, stock_actual, stock_minimo
            FROM repuestos
            WHERE activo = TRUE 
            AND stock_actual <= stock_minimo
            AND stock_minimo > 0
        """)
        
        for row in cursor.fetchall():
            alertas.append({
                "tipo": "stock_critico",
                "prioridad": "media",
                "titulo": f"Stock crítico: {row['codigo']}",
                "descripcion": f"Stock actual: {row['stock_actual']}, mínimo: {row['stock_minimo']}",
                "repuesto": row['codigo']
            })
        
        return {
            "alertas": alertas,
            "total": len(alertas),
            "timestamp": datetime.now().isoformat()
        }
        
    finally:
        cursor.close()
        connection.close()

@app.get("/usuarios")
async def get_usuarios(current_user: dict = Depends(get_current_user)):
    """Lista usuarios del sistema"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT 
                u.id, u.username, u.email, u.nombre, u.apellidos,
                u.cargo, u.activo, u.ultimo_acceso,
                a.nombre as area,
                GROUP_CONCAT(r.nombre) as roles
            FROM usuarios u
            LEFT JOIN areas a ON u.area_id = a.id
            LEFT JOIN usuarios_roles ur ON u.id = ur.usuario_id AND ur.activo = TRUE
            LEFT JOIN roles r ON ur.rol_id = r.id AND r.activo = TRUE
            WHERE u.activo = TRUE
            GROUP BY u.id
            ORDER BY u.nombre, u.apellidos
        """)
        
        usuarios = cursor.fetchall()
        
        # Convertir datetime a string
        for usuario in usuarios:
            if usuario['ultimo_acceso']:
                usuario['ultimo_acceso'] = usuario['ultimo_acceso'].isoformat()
        
        return {"usuarios": usuarios}
        
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)