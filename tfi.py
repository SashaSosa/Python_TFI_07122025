import mod_backend as be
import mod_frontend as fe
import os
import sys

def main():
    """
    Función principal de la aplicación. 
    Inicializa la base de datos y gestiona el bucle del menú.
    """
    
    # ---------------------------------------------------------------
    # Bloque de código para evitar problemas de rutas (REQUISITO)
    # ---------------------------------------------------------------
    # Esto asegura que la DB se cree en la misma carpeta que el script.
    try:
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
    except NameError:
        # Esto ocurre si el archivo se ejecuta en un entorno interactivo
        pass 
    except Exception as e:
        print(f"[ERROR CRÍTICO] No se pudo cambiar el directorio de trabajo: {e}")
        sys.exit(1)
        
    
    # 1. Inicialización de la base de datos
    be.crear_tabla()
    
    # 2. Bucle principal del menú
    while True:
        fe.mostrar_menu()
        opcion = fe.obtener_opcion()

        # Usamos 'match case' (permitido por el Apéndice 1)
        match opcion:
            case 1: # Registrar Nuevo Producto
                print("\n>>> Opción 1: Registrar Nuevo Producto")
                # Pedimos los datos (sin validación de 'vacío' en este caso, 
                # la validación fuerte la hace la DB con IntegrityError)
                datos = fe.pedir_datos_producto(es_actualizacion=False)
                
                # Intentamos agregar el producto
                # NOTA: La validación de que 'nombre', 'cantidad' y 'precio'
                # no estén vacíos o sean inválidos la hace la DB.
                # Aquí sólo nos aseguramos de no pasar 'None' accidentalmente.
                if datos['nombre'] and datos['cantidad'] is not None and datos['precio'] is not None:
                     be.agregar_producto(
                        datos['nombre'], datos['descripcion'], datos['cantidad'], 
                        datos['precio'], datos['categoria']
                    )
                else:
                    print("\n[ATENCIÓN] Faltan datos obligatorios (Nombre, Cantidad o Precio). Operación cancelada.")

            case 2: # Visualizar Todos los Productos
                print("\n>>> Opción 2: Visualizar Todos los Productos")
                productos = be.ver_productos()
                fe.mostrar_productos(productos)

            case 3: # Actualizar Producto por ID
                print("\n>>> Opción 3: Actualizar Producto por ID")
                id_act = fe.solicitar_id_producto("actualizar")
                if id_act > 0:
                    producto_existente = be.buscar_producto_por_id(id_act)
                    if producto_existente:
                        print(f"\n--- Producto actual (ID: {id_act}) ---")
                        fe.mostrar_producto.es_encabezado_impreso = False
                        fe.mostrar_producto(producto_existente)
                        print("\nIngrese los nuevos datos (deje en blanco para mantener el valor actual):")
                        
                        nuevos_datos = fe.pedir_datos_producto(es_actualizacion=True)
                        
                        be.actualizar_producto(
                            id_act, 
                            nuevos_datos['nombre'], nuevos_datos['descripcion'], 
                            nuevos_datos['cantidad'], nuevos_datos['precio'], 
                            nuevos_datos['categoria']
                        )
                    else:
                        print(f"[ADVERTENCIA] No se encontró producto con ID {id_act}.")

            case 4: # Eliminación de Productos por ID
                print("\n>>> Opción 4: Eliminar Producto por ID")
                id_elim = fe.solicitar_id_producto("eliminar")
                if id_elim > 0:
                    # La consigna solicita esto como opcional, asi que, seguimos la consigna.
                    be.eliminar_producto(id_elim)

            case 5: # Búsqueda de Producto por ID
                print("\n>>> Opción 5: Buscar Producto por ID")
                id_busc = fe.solicitar_id_producto("buscar")
                if id_busc > 0:
                    producto = be.buscar_producto_por_id(id_busc)
                    if producto:
                        print(f"\n[ÉXITO] Producto encontrado con ID {id_busc}:")
                        fe.mostrar_producto.es_encabezado_impreso = False
                        fe.mostrar_producto(producto)
                    else:
                        print(f"\n[ADVERTENCIA] Producto con ID {id_busc} no encontrado.")

            case 6: # Reporte de Bajo Stock
                print("\n>>> Opción 6: Reporte de Bajo Stock")
                print("\n--- REPORTE DE PRODUCTOS BAJO STOCK ---")
                
                # La consigna pide validar que la cantidad sea un entero positivo
                limite = fe.validar_entero_positivo("Ingrese el límite de cantidad (Stock <= Límite): ")
                
                if limite is not None:
                    productos_bajo_stock = be.reporte_bajo_stock(limite)
                    fe.mostrar_productos(productos_bajo_stock, 
                                         titulo=f"REPORTE: Stock igual o inferior a {limite}")
                else:
                    print("[ATENCIÓN] Operación cancelada, se requiere un límite de cantidad válido.")
            
            case 7: # Búsqueda Opcional por Nombre/Categoría
                print("\n>>> Opción 7: Búsqueda por Nombre o Categoría")
                
                print("Buscar por:")
                print(" [1] Nombre del Producto")
                print(" [2] Categoría")
                sub_opcion = fe.obtener_opcion() # Reutilizamos la función de opción
                
                if sub_opcion in [1, 2]:
                    campo = "nombre" if sub_opcion == 1 else "categoria"
                    valor = input(f"Ingrese el texto a buscar en el campo '{campo}': ")
                    if valor.strip():
                        productos = be.buscar_productos_por_texto(campo, valor.strip())
                        fe.mostrar_productos(productos, 
                                             titulo=f"RESULTADOS DE BÚSQUEDA POR {campo.upper()} ('{valor.strip()}')")
                    else:
                        print("[ATENCIÓN] La búsqueda no puede estar vacía.")
                else:
                    print("[ATENCIÓN] Sub-opción inválida. Volviendo al menú principal.")

            case 0: # Salir
                print("\nSaliendo de la aplicación. ¡Hasta pronto!")
                sys.exit(0)
        
        # Pausa antes de volver a mostrar el menú
        fe.pausa()

# Punto de entrada de la aplicación (REQUISITO)
if __name__ == '__main__':
    main()
