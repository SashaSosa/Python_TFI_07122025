import os
import mod_backend as be # Importamos el backend para usar sus funciones (ej: ver_productos)

# -----------------------------------------------------
# Funciones de Utilidad (tomadas de la consigna)
# -----------------------------------------------------

def limpiar_pantalla():
    """Limpia la pantalla de la terminal."""
    os.system('cls' if os.name == 'nt' else 'clear')
    return None

def pausa():
    """Pausa la ejecución y espera que el usuario presione una tecla."""
    if os.name == 'nt':
        os.system("pause")
    else:
        # Comando para sistemas Unix/Linux/macOS
        os.system('bash -c "read -n 1 -s -r -p \'Presione una tecla para continuar...\'"')
    return None

def validar_entero_positivo(mensaje):
    """
    Solicita al usuario un número entero positivo y lo valida.
    Vuelve a pedir el dato hasta que sea válido.
    """
    while True:
        try:
            valor = input(mensaje)
            # Si el usuario simplemente presiona Enter, retornamos None
            if valor == "":
                return None 
            
            entero = int(valor)
            if entero >= 0:
                return entero
            else:
                print("[ATENCIÓN] El valor debe ser un entero positivo (mayor o igual a cero).")
        except ValueError:
            print("[ATENCIÓN] Entrada inválida. Por favor, ingrese un número entero.")

def validar_real_positivo(mensaje):
    """
    Solicita al usuario un número real (precio) que sea positivo y lo valida.
    """
    while True:
        try:
            valor = input(mensaje)
            # Si el usuario simplemente presiona Enter, retornamos None
            if valor == "":
                return None
            
            real = float(valor)
            if real > 0:
                return real
            else:
                print("[ATENCIÓN] El precio debe ser un número real mayor a cero.")
        except ValueError:
            print("[ATENCIÓN] Entrada inválida. Por favor, ingrese un número.")

# -----------------------------------------------------
# Funciones de Interfaz de Usuario y Menú
# -----------------------------------------------------

def mostrar_menu():
    """Imprime el menú principal de la aplicación."""
    limpiar_pantalla()
    print("=" * 40)
    print("      SISTEMA DE GESTIÓN DE INVENTARIO")
    print("=" * 40)
    print(" [1] Registrar Nuevo Producto")
    print(" [2] Visualizar Todos los Productos")
    print(" [3] Actualizar Producto por ID")
    print(" [4] Eliminar Producto por ID")
    print(" [5] Buscar Producto por ID")
    print(" [6] Reporte de Bajo Stock")
    print(" [7] Buscar Producto por Nombre/Categoría (Opcional)")
    print(" [0] Salir de la Aplicación")
    print("-" * 40)

def obtener_opcion():
    """
    Pide y valida la opción del menú ingresada por el usuario.
    Vuelve a pedir hasta que la opción sea válida.
    """
    while True:
        opcion = input("Ingrese su opción (0-7): ")
        try:
            opcion_int = int(opcion)
            if 0 <= opcion_int <= 7:
                return opcion_int
            else:
                print("[ATENCIÓN] Opción fuera de rango. Por favor, ingrese un número entre 0 y 7.")
        except ValueError:
            print("[ATENCIÓN] Entrada inválida. Por favor, ingrese el número de la opción deseada.")

# -----------------------------------------------------
# Funciones para Impresión de Datos
# -----------------------------------------------------

def mostrar_producto(producto):
    """
    Imprime los detalles de un solo producto de manera formateada.
    La tupla del producto es: (id, nombre, descripcion, cantidad, precio, categoria)
    """
    # Formateamos el precio para que siempre tenga 2 decimales
    precio_formateado = f"${producto[4]:.2f}"
    
    # Encabezados
    if mostrar_producto.es_encabezado_impreso is False:
        print("-" * 100)
        print(f"{'ID':<5} {'NOMBRE':<30} {'DESCRIPCIÓN':<30} {'CANTIDAD':<10} {'PRECIO':<10} {'CATEGORÍA':<15}")
        print("-" * 100)
        mostrar_producto.es_encabezado_impreso = True
    
    # Contenido del producto
    print(f"{producto[0]:<5} {producto[1]:<30} {producto[2]:<30} {producto[3]:<10} {precio_formateado:<10} {producto[5]:<15}")
    
# Inicializamos un atributo para controlar la impresión de encabezados
mostrar_producto.es_encabezado_impreso = False 

def mostrar_productos(productos, titulo="LISTADO COMPLETO DE PRODUCTOS"):
    """
    Imprime una lista de productos si existe, si no, muestra un mensaje.
    """
    limpiar_pantalla()
    print("=" * (len(titulo) + 4))
    print(f"  {titulo}")
    print("=" * (len(titulo) + 4))
    
    if not productos:
        print("\n[INFO] No hay productos registrados o la búsqueda no arrojó resultados.")
        return

    # Resetear el control de encabezado antes de imprimir un nuevo listado
    mostrar_producto.es_encabezado_impreso = False
    
    for producto in productos:
        mostrar_producto(producto)
    
    print("-" * 100)

# -----------------------------------------------------
# Funciones para Capturar Input
# -----------------------------------------------------

def pedir_datos_producto(es_actualizacion=False):
    """
    Solicita todos los datos necesarios para un producto.
    Retorna un diccionario con los datos.
    """
    print("\n" + "=" * 40)
    if es_actualizacion:
        print("      ACTUALIZACIÓN DE PRODUCTO")
        print("(Deje vacío y presione Enter para NO actualizar un campo)")
    else:
        print("        REGISTRO DE NUEVO PRODUCTO")
    print("=" * 40)

    nombre = input("Nombre del Producto (máx 30 caracteres): ")
    
    # Si es actualización y el usuario deja vacío, el valor real que pasamos es None 
    # para que el backend sepa no actualizarlo.
    if es_actualizacion and nombre == "":
        nombre = None
    
    descripcion = input("Descripción Breve: ")
    if es_actualizacion and descripcion == "":
        descripcion = None
        
    # La cantidad debe ser un entero positivo o None si está vacío
    cantidad = validar_entero_positivo("Cantidad Disponible (>= 0): ")

    # El precio debe ser un real positivo o None si está vacío
    precio = validar_real_positivo("Precio Unitario (> 0.00): ")

    categoria = input("Categoría: ")
    if es_actualizacion and categoria == "":
        categoria = None
        
    # Devolvemos los datos en un diccionario
    return {
        'nombre': nombre,
        'descripcion': descripcion,
        'cantidad': cantidad,
        'precio': precio,
        'categoria': categoria,
    }

def solicitar_id_producto(accion):
    """Solicita un ID de producto para buscar, actualizar o eliminar."""
    limpiar_pantalla()
    print(f"\n--- {accion.upper()} PRODUCTO POR ID ---")
    
    while True:
        try:
            # Usamos input directamente para permitir el break/exit
            id_str = input(f"Ingrese el ID del producto a {accion} (0 para volver): ")
            if id_str == '0':
                return 0
            
            id_int = int(id_str)
            if id_int > 0:
                return id_int
            else:
                print("[ATENCIÓN] El ID debe ser un número entero positivo.")
        except ValueError:
            print("[ATENCIÓN] Entrada inválida. Por favor, ingrese un número de ID.")
            