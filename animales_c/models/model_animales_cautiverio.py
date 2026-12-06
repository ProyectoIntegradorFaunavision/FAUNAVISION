from conexionBD import conectar
from models.model_especies import Especies


class AnimalesC:

    def __init__(
        self,
        codigo,
        especie,
        sexo,
        fNacimiento,
        fIngreso,
        peso,
        estado_salud,
        observaciones,
    ):
        self._codigo = codigo
        self._especie = especie
        self._sexo = sexo
        self._fNacimiento = fNacimiento
        self._fIngreso = fIngreso
        self._peso = peso
        self._estado_salud = estado_salud
        self._observaciones = observaciones

    @property
    def codigo(self):
        return self._codigo

    @property
    def especie(self):
        return self._especie

    @property
    def sexo(self):
        return self._sexo

    @property
    def fNacimiento(self):
        return self._fNacimiento

    @property
    def fIngreso(self):
        return self._fIngreso

    @property
    def peso(self):
        return self._peso

    @property
    def estado_salud(self):
        return self._estado_salud

    @property
    def observaciones(self):
        return self._observaciones

    @codigo.setter
    def codigo(self, codigo):
        self._codigo = codigo

    @especie.setter
    def especie(self, especie):
        self._especie = especie

    @sexo.setter
    def sexo(self, sexo):
        self._sexo = sexo

    @peso.setter
    def peso(self, peso):
        self._peso = peso

    @estado_salud.setter
    def estado_salud(self, estado_salud):
        self._estado_salud = estado_salud

    @fNacimiento.setter
    def fNacimiento(self, fNacimiento):
        self._fNacimiento = fNacimiento

    @fIngreso.setter
    def fIngreso(self, fIngreso):
        self._fIngreso = fIngreso

    @observaciones.setter
    def observaciones(self, observaciones):
        self._observaciones = observaciones



    def id_resuelto(self):
        valor_esp = str(self._especie).strip()
        if not valor_esp:
            return False

        # Si ya viene como entero/dígito, lo convertimos directo
        if valor_esp.isdigit():
            self._especie = int(valor_esp)
            return True

        coincidencias = Especies.filtrar(valor_esp)
        resuelto = None

        if coincidencias:
            texto_lower = valor_esp.lower()
            encontrado = False

            for fila in coincidencias:
                if not encontrado:
                    id_esp = str(fila[0]).strip().lower()
                    nom_esp = str(fila[1]).strip().lower() if len(fila) > 1 and fila[1] else ""
                    nom_cie = str(fila[2]).strip().lower() if len(fila) > 2 and fila[2] else ""
                    if texto_lower in (id_esp, nom_esp, nom_cie):
                        resuelto = fila[0]
                        encontrado = True

            if resuelto is None and len(coincidencias) == 1:
                resuelto = coincidencias[0][0]

        if resuelto is None:
            return False

        try:
            self._especie = int(resuelto)
            return True
        except (ValueError, TypeError):
            return False

    def insertar(self):
        if not self.id_resuelto():
            print(f"No se pudo insertar animal: especie no encontrada '{self._especie}'")
            return False
        
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute(
                    """
                    insert into animales_c (
                    codigo,
                    especie,
                    sexo,
                    fNacimiento,
                    fIngreso,
                    peso,
                    estado_salud,
                    observaciones
                    )values
                    (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        self._codigo,
                        self._especie,
                        self._sexo,
                        self._fNacimiento,
                        self._fIngreso,
                        self._peso,
                        self._estado_salud,
                        self._observaciones,
                    ),
                )
                conexion.commit()
                return True
            except Exception as e:
                print(f"Error al insertar animal: {e}")
                return False

    def actualizar(self):
        if not self.id_resuelto():
            print(f"No se pudo actualizar animal: especie no encontrada '{self._especie}'")
            return False
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute(
                    """
                    UPDATE animales_c SET especie=?,
                    sexo=?, fNacimiento=?, fIngreso=?, 
                    peso=?, estado_salud=?,
                    observaciones=? WHERE codigo=?
                    """,
                    (
                        self._especie,
                        self._sexo,
                        self._fNacimiento,
                        self._fIngreso,
                        self._peso,
                        self._estado_salud,
                        self._observaciones,
                        self._codigo,
                    ),
                )
                conexion.commit()
                return True
            except:
                return False

    @staticmethod
    def eliminar(criterio):
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute("DELETE FROM animales_c WHERE codigo = ?", (criterio,))
                conexion.commit()
                return cursor.rowcount > 0
            except sqlite3.Error as error:
                print("Error al eliminar animal:", error)
            return False

    @staticmethod
    def mostrar():
        conexion = conectar()
        if not conexion:
            return []
        try:
            cursor = conexion.cursor()
            cursor.execute(
                """
                SELECT
                    a.codigo,
                    COALESCE(e.nombre_especie, CAST(a.especie AS TEXT)) AS especie,
                    a.sexo,
                    a.fNacimiento,
                    a.fIngreso,
                    a.peso,
                    a.estado_salud,
                    a.observaciones
                FROM animales_c a
                LEFT JOIN especies e ON a.especie = e.id_especie
                """
            )
            return cursor.fetchall()
        except Exception as error:
            print("Error al mostrar animales:", error)
            return []
        finally:
            conexion.close()
    @staticmethod
    def buscar(criterio):
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute(
                    "SELECT * FROM animales_c WHERE codigo=? OR especie=?",
                    (criterio, criterio),
                )
                return cursor.fetchone()
            except:
                return None

    @staticmethod
    def filtrar(criterio):
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                patron = f"%{criterio}%"
                cursor.execute(
                    """
                    SELECT * FROM animales_c
                    WHERE LOWER(codigo) LIKE LOWER(?)
                    OR LOWER(especie) LIKE LOWER(?)
                    OR LOWER(estado_salud) LIKE LOWER(?)
                    """,
                    (patron, patron, patron),
                )
                return cursor.fetchall()
            except:
                return []