import sqlite3
import sys

# Constante para el nombre de la base de datos
NOMBRE_DB = 'inventario.db'
TABLA_PRODUCTOS = 'productos'

def obtener_conexion(): # ¡Nombre de la función cambiado! Ahora solo retorna la conexión
    """
    Establece la conexión con la base de datos.
    En caso de error de base de datos, imprime un mensaje y sale del programa.
    """
    try:
        # Usamos 'with' para la conexión, lo cual es buena práctica (Apéndice 1)
        # Importante: la conexión de sqlite3 por sí misma es un gestor de contexto.
        conexion = sqlite3.connect(NOMBRE_DB)
        return conexion # Solo retornamos la conexión
    except sqlite3.Error as e:
        print(f"\n[ERROR CRÍTICO] Error al conectar con la base de datos: {e}")
        # El profesor pidio que se saliera del programa en caso de un error general de DB
        sys.exit(1)

def crear_tabla():
    """
    Crea la tabla de productos si no existe, utilizando las constraints
    y validaciones especificadas en la consigna.
    """
    print(f"\nIntentando conectar a '{NOMBRE_DB}' y crear la tabla '{TABLA_PRODUCTOS}'...")
    
    create_table_sql = f'''
    CREATE TABLE IF NOT EXISTS "{TABLA_PRODUCTOS}" (
        "id"          INTEGER NOT NULL UNIQUE,
        "nombre"      TEXT NOT NULL 
                      CHECK((trim("nombre") <> '' AND trim("nombre") GLOB '[A-Za-z0-9]*') AND length("nombre") <= 30),
        "descripcion" TEXT,
        "cantidad"    INTEGER NOT NULL CHECK(("cantidad" >= 0)),
        "precio"      REAL NOT NULL CHECK(("precio" > 0)),
        "categoria"   TEXT,
        PRIMARY KEY("id" AUTOINCREMENT)
    ) STRICT;''' # La cláusula STRICT mejora la robustez de los tipos de datos

    try:
        # AHORA USAMOS 'with' SOLO CON LA CONEXIÓN
        with obtener_conexion() as conexion:
            cursor = conexion.cursor() # Creamos el cursor dentro del bloque 'with'
            cursor.execute(create_table_sql)
            # Ya no es necesario conexion.commit() aquí, 
            # ya que 'with conexion:' lo hace automáticamente al finalizar el bloque.
            print("[INFO] La tabla 'productos' está lista o ya existía.")
    except sqlite3.Error as e:
        print(f"\n[ERROR CRÍTICO] Falló la creación/verificación de la tabla: {e}")
        sys.exit(1)

def agregar_producto(nombre, descripcion, cantidad, precio, categoria):
    """
    Inserta un nuevo producto en la tabla.
    Maneja el error de integridad (IntegrityError) si falla alguna constraint.
    """
    sql_insert = f"""
    INSERT INTO {TABLA_PRODUCTOS} 
    (nombre, descripcion, cantidad, precio, categoria) 
    VALUES (?, ?, ?, ?, ?)
    """
    datos = (nombre, descripcion, cantidad, precio, categoria)
    
    try:
        with obtener_conexion() as conexion:
            cursor = conexion.cursor()
            cursor.execute(sql_insert, datos)
            # conexion.commit() ya no es estrictamente necesario, pero lo dejo.
            # conexion.commit()
            print(f"\n[ÉXITO] Producto '{nombre}' registrado correctamente.")
            return True
    except sqlite3.IntegrityError as e:
        print(f"\n[ADVERTENCIA] Error de integridad al agregar producto: Verifique los datos ingresados.")
        print(f"Detalle del error: {e}")
        return False
    except sqlite3.Error as e:
        print(f"\n[ERROR CRÍTICO] Error general de base de datos al insertar: {e}")
        sys.exit(1)

def ver_productos():
    """
    Recupera todos los productos de la base de datos.
    Retorna una lista de tuplas con los productos.
    """
    sql_select_all = f"SELECT * FROM {TABLA_PRODUCTOS}"
    try:
        with obtener_conexion() as conexion:
            cursor = conexion.cursor()
            cursor.execute(sql_select_all)
            productos = cursor.fetchall()
            return productos
    except sqlite3.Error as e:
        print(f"\n[ERROR CRÍTICO] Error general de base de datos al leer productos: {e}")
        sys.exit(1)

def actualizar_producto(id_producto, nombre, descripcion, cantidad, precio, categoria):
    """
    Actualiza los datos de un producto por su ID.
    Solo actualiza los campos si no están vacíos (no son None o cadena vacía).
    """
    # Construir la parte SET de la query dinámicamente
    campos_a_actualizar = []
    valores = []

    if nombre is not None and nombre != "":
        campos_a_actualizar.append("nombre = ?")
        valores.append(nombre)
    if descripcion is not None and descripcion != "":
        campos_a_actualizar.append("descripcion = ?")
        valores.append(descripcion)
    if cantidad is not None: # La cantidad puede ser 0, pero se valida que sea >= 0
        campos_a_actualizar.append("cantidad = ?")
        valores.append(cantidad)
    if precio is not None:
        campos_a_actualizar.append("precio = ?")
        valores.append(precio)
    if categoria is not None and categoria != "":
        campos_a_actualizar.append("categoria = ?")
        valores.append(categoria)
    
    if not campos_a_actualizar:
        print("\n[ADVERTENCIA] No se proporcionaron campos válidos para actualizar.")
        return False

    # El ID es el último valor en la tupla de valores para la cláusula WHERE
    sql_update = f"""
    UPDATE {TABLA_PRODUCTOS} 
    SET {", ".join(campos_a_actualizar)} 
    WHERE id = ?
    """
    valores.append(id_producto)
    
    try:
        with obtener_conexion() as conexion:
            cursor = conexion.cursor()
            cursor.execute(sql_update, tuple(valores))
            # conexion.commit()
            if cursor.rowcount > 0:
                print(f"\n[ÉXITO] Producto con ID {id_producto} actualizado correctamente.")
                return True
            else:
                print(f"\n[ADVERTENCIA] Producto con ID {id_producto} no encontrado.")
                return False
    except sqlite3.IntegrityError as e:
        print(f"\n[ADVERTENCIA] Error de integridad al actualizar: Verifique que los nuevos datos cumplan las reglas.")
        print(f"Detalle del error: {e}")
        return False
    except sqlite3.Error as e:
        print(f"\n[ERROR CRÍTICO] Error general de base de datos al actualizar: {e}")
        sys.exit(1)

def eliminar_producto(id_producto):
    """
    Elimina un producto por su ID.
    """
    sql_delete = f"DELETE FROM {TABLA_PRODUCTOS} WHERE id = ?"
    try:
        with obtener_conexion() as conexion:
            cursor = conexion.cursor()
            cursor.execute(sql_delete, (id_producto,))
            # conexion.commit()
            if cursor.rowcount > 0:
                print(f"\n[ÉXITO] Producto con ID {id_producto} eliminado correctamente.")
                return True
            else:
                print(f"\n[ADVERTENCIA] Producto con ID {id_producto} no encontrado para eliminar.")
                return False
    except sqlite3.Error as e:
        print(f"\n[ERROR CRÍTICO] Error general de base de datos al eliminar: {e}")
        sys.exit(1)

def buscar_producto_por_id(id_producto):
    """
    Busca un único producto por su ID.
    Retorna la tupla del producto o None si no se encuentra.
    """
    sql_search = f"SELECT * FROM {TABLA_PRODUCTOS} WHERE id = ?"
    try:
        with obtener_conexion() as conexion:
            cursor = conexion.cursor()
            cursor.execute(sql_search, (id_producto,))
            producto = cursor.fetchone()
            return producto
    except sqlite3.Error as e:
        print(f"\n[ERROR CRÍTICO] Error general de base de datos al buscar por ID: {e}")
        sys.exit(1)

def reporte_bajo_stock(limite_cantidad):
    """
    Busca y retorna una lista de productos con cantidad menor o igual al límite.
    """
    sql_reporte = f"SELECT * FROM {TABLA_PRODUCTOS} WHERE cantidad <= ?"
    try:
        with obtener_conexion() as conexion:
            cursor = conexion.cursor()
            cursor.execute(sql_reporte, (limite_cantidad,))
            productos = cursor.fetchall()
            return productos
    except sqlite3.Error as e:
        print(f"\n[ERROR CRÍTICO] Error general de base de datos al generar reporte: {e}")
        sys.exit(1)

# Opcional (si se implementa la búsqueda por nombre/categoría):
def buscar_productos_por_texto(campo, valor):
    """
    Busca productos por nombre o categoría (búsqueda parcial).
    """
    # Usamos LIKE para búsquedas parciales (no case sensitive en SQLite)
    sql_search = f"SELECT * FROM {TABLA_PRODUCTOS} WHERE {campo} LIKE ?"
    try:
        with obtener_conexion() as conexion:
            cursor = conexion.cursor()
            # Añadir '%' para búsqueda parcial (comodín)
            cursor.execute(sql_search, (f'%{valor}%',)) 
            productos = cursor.fetchall()
            return productos
    except sqlite3.Error as e:
        print(f"\n[ERROR CRÍTICO] Error general de base de datos al buscar por texto: {e}")
        sys.exit(1)
