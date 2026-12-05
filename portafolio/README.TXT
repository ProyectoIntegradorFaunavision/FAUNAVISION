# FAUNAVISIÓN — Sistema de escritorio que gestiona Fauna en cautiverio, para su control medico.

**FAUNAVISIÓN** es una aplicación de escritorio diseñada para centralizar y agilizar la gestión clínica de los animales en cautiverio del **Parque Ecológico "El Tecuán"**. 

El sistema resuelve la dispersión en el seguimiento médico mediante el registro estructurado de:
- **Ejemplares y especies:** catálogo y control general de la fauna bajo resguardo.
- **Expedientes clínicos:** historial médico detallado, diagnósticos, peso y fechas de próximas revisiones.
- **Personal y tratamientos:** asignación del médico veterinario responsable y control de los medicamentos administrados en cada atención.


### Para usuarios finales

* **Sistema operativo:** Windows 10/11, macOS 11+ o Linux (64 bits).
* **Base de datos:** No requiere instalación previa; la aplicación incluye SQLite3 integrado y crea automáticamente su base de datos local.
* **Almacenamiento:** Al menos 30 MB de espacio libre en disco para la aplicación y el crecimiento de los datos locales.
* **Permisos:** Permisos de lectura y escritura en el directorio de datos de usuario del sistema.

### Para desarrollo y compilación

* **Lenguaje / Entorno:** Python 3.10+
* **Driver de SQLite:** sqlite3 (incluido en Python)
* **Herramientas de compilación (si aplica):** Visual Studio Build Tools para compilar binarios nativos del conector.
* **Cliente SQLite (opcional):** DB Browser for SQLite (https://sqlitebrowser.org) o extensión de SQLite en VS Code para inspeccionar el archivo `.db` durante el desarrollo.

### Configuración de la Base de Datos

* El archivo de base de datos (`faunavision.db`) se genera automáticamente en el primer inicio de la aplicación.
* **Respaldos:** Para hacer una copia de seguridad, basta con copiar el archivo `.db` mientras la aplicación esté cerrada.

## Estructura del proyecto

### Modelo, vista y controlador 

* **Modelo:** La estructura de la carpeta models, cuenta con todos los modulos de manera individual, cada uno de ellos gestiona la conexión a la base de datos con lenguaje sql.
	- animales.py.
	- especies.py.
	- veterinarios.py
	- medicamentos.py
	- expediente.py
* **Controlador:** Permite la gestión de los procesos dentro del proyecto, conectando la vista y el modelo. 
	- animales_controller.py
	- especies_controller.py
	- veterinarios_controller.py
	- medicamentos_controller.py
	- expediente_controller.py
* **Vista:** Modulo que muestra las interfaces dentro del proyecto, dividiendo en cada uno de los módulos las ventanas emergentes creadas dentro del proyecto.

## Autores

* Samantha Elizabeth Enriquez Enriquez
* Maria Fernanda Espinoza Ruvalcaba
* Edgar Fernando Flores 
	



