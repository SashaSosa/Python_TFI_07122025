PROYECTO FINAL INTRODUCCIÓN A PYTHON
Nombre del Proyecto: Sistema de Gestión de Inventario
Autor: Sebastian Sosa
DNI: 29018611
Fecha de Entrega: 01/12/2025

Descripción:
Aplicación de consola para la gestión de un inventario simple utilizando SQLite 3 como base de datos persistente. Implementa las funcionalidades CRUD (Crear, Leer, Actualizar, Eliminar) y reportes de bajo stock.

Estructura de Archivos:

tfi.py: Módulo principal y punto de entrada.

mod_backend.py: Contiene toda la lógica de interacción con la base de datos (SQLite).

mod_frontend.py: Contiene las funciones de la interfaz de usuario, menú y validación de entradas.

inventario.db: Archivo de la base de datos (se genera automáticamente al ejecutar tfi.py por primera vez).

Requisitos:

Python 3.x

Módulos estándar: os, sqlite3.

Ejecución:
Ejecutar el archivo tfi.py:
$ python tfi.py
