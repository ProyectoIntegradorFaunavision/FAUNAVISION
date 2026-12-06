from conexionBD import conectar


class Medicamentos:

    def __init__(
        self,
        id_medicamento,
        nombre_medicamento,
        tipo,
        laboratorio,
        stock,
        descripcion,
        ):
        self._id_medicamento = id_medicamento
        self._nombre_medicamento = nombre_medicamento
        self._tipo = tipo
        self._laboratorio = laboratorio
        self._stock = stock
        self._descripcion = descripcion

    @property
    def id_medicamento(self):
        return self._id_medicamento

    @property
    def nombre_medicamento(self):
        return self._nombre_medicamento

    @property
    def tipo(self):
        return self._tipo

    @property
    def laboratorio(self):
        return self._laboratorio

    @property
    def stock(self):
        return self._stock

    @property
    def descripcion(self):
        return self._descripcion

    @id_medicamento.setter
    def id_medicamento(self, id_medicamento):
        self._id_medicamento = id_medicamento

    @nombre_medicamento.setter
    def nombre_medicamento(self, nombre_medicamento):
        self._nombre_medicamento = nombre_medicamento

    @tipo.setter
    def tipo(self, tipo):
        self._tipo = tipo

    @laboratorio.setter
    def laboratorio(self, laboratorio):
        self._laboratorio = laboratorio

    @stock.setter
    def stock(self, stock):
        self._stock = stock

    @descripcion.setter
    def descripcion(self, descripcion):
        self._descripcion = descripcion

    def insertar(self):
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute(
                    "INSERT INTO medicamentos VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        self._id_medicamento,
                        self._nombre_medicamento,
                        self._tipo,
                        self._laboratorio,
                        self._stock,
                        self._descripcion,
                    ),
                )
                conexion.commit()
                return True
            except Exception as e:
                print(f"Error al insertar medicamento: {e}")
                return False

    def actualizar(self):
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute(
                    """
                    UPDATE medicamentos SET nombre_medicamento=?,
                    tipo=?, laboratorio=?, stock=?,
                    descripcion=? WHERE id_medicamento=?
                    """,
                    (
                        self._nombre_medicamento,
                        self._tipo,
                        self._laboratorio,
                        self._stock,
                        self._descripcion,
                        self._id_medicamento,
                    ),
                )
                conexion.commit()
                return True
            except Exception as e:
                print(f"Error al actualizar medicamento: {e}")
                return False

    @staticmethod
    def eliminar(criterio):
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute(
                    "DELETE FROM medicamentos WHERE id_medicamento=?",
                    (criterio,),
                )
                conexion.commit()
                return True
            except Exception as e:
                print(f"Error al eliminar medicamento: {e}")
                return False

    @staticmethod
    def mostrar():
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute("SELECT * FROM medicamentos")
                return cursor.fetchall()
            except Exception as e:
                print(f"Error al mostrar medicamentos: {e}")
                return []

    @staticmethod
    def buscar(criterio):
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute(
                    "SELECT * FROM medicamentos WHERE id_medicamento=? OR nombre_medicamento=?",
                    (criterio, criterio),
                )
                return cursor.fetchone()
            except Exception as e:
                print(f"Error al buscar medicamento: {e}")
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
                    SELECT * FROM medicamentos
                    WHERE LOWER(id_medicamento) LIKE LOWER(?)
                    OR LOWER(nombre_medicamento) LIKE LOWER(?)
                    OR LOWER(tipo) LIKE LOWER(?)
                    OR LOWER(laboratorio) LIKE LOWER(?)
                    """,
                    (patron, patron, patron, patron),
                )
                return cursor.fetchall()
            except Exception as e:
                print(f"Error al filtrar medicamentos: {e}")
                return []



