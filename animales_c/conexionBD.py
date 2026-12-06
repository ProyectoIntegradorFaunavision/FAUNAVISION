import os
import sqlite3

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "faunavision.db")


def crear_db():
    try:
        conexion = sqlite3.connect(DB_PATH)
        cursor = conexion.cursor()
        cursor.execute("PRAGMA foreign_keys = ON;")

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS especies(
                id_especie INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_especie TEXT NOT NULL,
                nombre_cientifico TEXT NOT NULL UNIQUE
            )
            ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS animales_c(
                codigo TEXT PRIMARY KEY,
                especie INTEGER NOT NULL,
                sexo TEXT NOT NULL CHECK (sexo IN ('Hembra', 'Macho')),
                fNacimiento TEXT NOT NULL,
                fIngreso TEXT NOT NULL,
                peso REAL NOT NULL DEFAULT 0.0,
                estado_salud TEXT NOT NULL CHECK (estado_salud IN ('Bueno', 'Regular', 'Malo')),
                observaciones TEXT,
                FOREIGN KEY (especie) REFERENCES especies(id_especie)
            )
            ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS medicamentos(
                id_medicamento INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_medicamento TEXT NOT NULL,
                tipo TEXT NOT NULL,
                laboratorio TEXT NOT NULL,
                stock INTEGER NOT NULL,
                descripcion TEXT
            )
            ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS veterinarios(
                num_empleado INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                apellido1 TEXT NOT NULL,
                apellido2 TEXT NOT NULL,
                cargo TEXT NOT NULL,
                calle TEXT NOT NULL,
                col TEXT NOT NULL,
                num INTEGER NOT NULL,
                codigo_postal INTEGER NOT NULL,
                telefono TEXT NOT NULL,
                correo TEXT NOT NULL UNIQUE
            )
            ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expedientes(
                id_historial INTEGER PRIMARY KEY AUTOINCREMENT,
                animal TEXT NOT NULL,
                veterinario INTEGER NOT NULL,
                medicamento INTEGER NOT NULL,
                fechaAplicacion TEXT NOT NULL,
                fechaProxima TEXT NOT NULL,
                tipo_evento TEXT NOT NULL,
                peso_actual REAL NOT NULL,
                diagnostico_motivo TEXT NOT NULL,
                FOREIGN KEY (animal) REFERENCES animales_c(codigo),
                FOREIGN KEY (veterinario) REFERENCES veterinarios(num_empleado),
                FOREIGN KEY (medicamento) REFERENCES medicamentos(id_medicamento)
            )
            ''')

        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS trg_actualizar_peso_insert
            AFTER INSERT ON expedientes
            BEGIN
                UPDATE animales_c
                SET peso = NEW.peso_actual
                WHERE codigo = NEW.animal;
            END;
            ''')

        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS trg_actualizar_peso_update
            AFTER UPDATE OF peso_actual ON expedientes
            BEGIN
                UPDATE animales_c
                SET peso = NEW.peso_actual
                WHERE codigo = NEW.animal;
            END;
            ''')

        conexion.commit()
        conexion.close()
    except sqlite3.Error as e:
        print(f"Error al crear la base de datos: {e}")

def conectar():
    try:
        if not os.path.exists(DB_PATH):
            crear_db()
        else:
            conexion_tmp = sqlite3.connect(DB_PATH)
            cur_tmp = conexion_tmp.cursor()
            cur_tmp.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='expedientes'")
            existe = cur_tmp.fetchone()
            conexion_tmp.close()
            if not existe:
                crear_db()
        conexion = sqlite3.connect(DB_PATH)
        conexion.execute("PRAGMA foreign_keys = ON;")
        return conexion
    except sqlite3.Error as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None