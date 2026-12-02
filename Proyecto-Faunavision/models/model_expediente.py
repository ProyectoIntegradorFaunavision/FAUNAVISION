import sqlite3
from conexionBD import conectar


class Expedientes:
    def __init__(
        self,
        id_historial=None,
        animal=None,
        veterinario=None,
        medicamento=None,
        fechaAplicacion=None,
        fechaProxima=None,
        tipo_evento=None,
        peso_actual=None,
        diagnostico_motivo=None,
    ):
        self._id_historial = id_historial
        self._animal = animal
        self._veterinario = veterinario
        self._medicamento = medicamento
        self._fechaAplicacion = fechaAplicacion
        self._fechaProxima = fechaProxima
        self._tipo_evento = tipo_evento
        self._peso_actual = peso_actual
        self._diagnostico_motivo = diagnostico_motivo

    @property
    def id_historial(self):
        return self._id_historial

    @id_historial.setter
    def id_historial(self, id_historial):
        self._id_historial = id_historial

    @property
    def animal(self):
        return self._animal

    @animal.setter
    def animal(self, animal):
        self._animal = animal

    @property
    def veterinario(self):
        return self._veterinario

    @veterinario.setter
    def veterinario(self, veterinario):
        self._veterinario = veterinario

    @property
    def medicamento(self):
        return self._medicamento

    @medicamento.setter
    def medicamento(self, medicamento):
        self._medicamento = medicamento

    @property
    def fechaAplicacion(self):
        return self._fechaAplicacion

    @fechaAplicacion.setter
    def fechaAplicacion(self, fechaAplicacion):
        self._fechaAplicacion = fechaAplicacion

    @property
    def fechaProxima(self):
        return self._fechaProxima

    @fechaProxima.setter
    def fechaProxima(self, fechaProxima):
        self._fechaProxima = fechaProxima

    @property
    def tipo_evento(self):
        return self._tipo_evento

    @tipo_evento.setter
    def tipo_evento(self, tipo_evento):
        self._tipo_evento = tipo_evento

    @property
    def peso_actual(self):
        return self._peso_actual

    @peso_actual.setter
    def peso_actual(self, peso_actual):
        self._peso_actual = peso_actual

    @property
    def diagnostico_motivo(self):
        return self._diagnostico_motivo

    @diagnostico_motivo.setter
    def diagnostico_motivo(self, diagnostico_motivo):
        self._diagnostico_motivo = diagnostico_motivo

    def agregar(self):
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute(
                    """
                    INSERT INTO expedientes
                    (id_historial, animal, veterinario, medicamento, fechaAplicacion, fechaProxima, tipo_evento, peso_actual, diagnostico_motivo)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        self._id_historial,
                        self._animal,
                        self._veterinario,
                        self._medicamento,
                        self._fechaAplicacion,
                        self._fechaProxima,
                        self._tipo_evento,
                        self._peso_actual,
                        self._diagnostico_motivo,
                    ),
                )
                conexion.commit()
                return True
            except sqlite3.Error:
                raise
            finally:
                conexion.close()
        return False

    def actualizar(self):
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute(
                    """
                    UPDATE expedientes SET
                    animal = ?, veterinario = ?, medicamento = ?, fechaAplicacion = ?,
                    fechaProxima = ?, tipo_evento = ?, peso_actual = ?, diagnostico_motivo = ?
                    WHERE id_historial = ?
                    """,
                    (
                        self._animal,
                        self._veterinario,
                        self._medicamento,
                        self._fechaAplicacion,
                        self._fechaProxima,
                        self._tipo_evento,
                        self._peso_actual,
                        self._diagnostico_motivo,
                        self._id_historial,
                    ),
                )
                conexion.commit()
                return True
            except sqlite3.Error:
                raise
            finally:
                conexion.close()
        return False

    def borrar(self, id_historial=None):
        target_id = id_historial if id_historial is not None else self._id_historial
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute("DELETE FROM expedientes WHERE id_historial = ?", (target_id,))
                conexion.commit()
                return True
            except sqlite3.Error:
                raise
            finally:
                conexion.close()
        return False

    @staticmethod
    def mostrar(busqueda=""):
        conexion = conectar()
        if not conexion:
            return []
        try:
            cursor = conexion.cursor()
            if busqueda:
                query = """
                    SELECT id_historial, animal, veterinario, medicamento, fechaAplicacion, fechaProxima, tipo_evento, peso_actual, diagnostico_motivo
                    FROM expedientes WHERE tipo_evento LIKE ? OR diagnostico_motivo LIKE ? OR id_historial LIKE ?
                """
                param = f"%{busqueda}%"
                cursor.execute(query, (param, param, param))
            else:
                cursor.execute(
                    "SELECT id_historial, animal, veterinario, medicamento, fechaAplicacion, fechaProxima, tipo_evento, peso_actual, diagnostico_motivo FROM expedientes"
                )
            return cursor.fetchall()
        finally:
            conexion.close()

    @staticmethod
    def obtener_detalle(id_historial):
        conexion = conectar()
        if not conexion:
            return None
        try:
            cursor = conexion.cursor()
            cursor.execute(
                """
                SELECT e.id_historial, e.animal, es.nombre_especie,
                       e.veterinario, v.nombre, v.apellido1, v.apellido2,
                       e.medicamento, m.nombre_medicamento,
                       e.fechaAplicacion, e.fechaProxima, e.tipo_evento,
                       e.peso_actual, e.diagnostico_motivo
                FROM expedientes e
                LEFT JOIN animales_c a ON a.codigo = e.animal
                LEFT JOIN especies es ON es.id_especie = a.especie
                LEFT JOIN veterinarios v ON v.num_empleado = e.veterinario
                LEFT JOIN medicamentos m ON m.id_medicamento = e.medicamento
                WHERE e.id_historial = ?
                """,
                (id_historial,),
            )
            fila = cursor.fetchone()
        finally:
            conexion.close()

        if not fila:
            return None

        partes_vet = [p for p in (fila[4], fila[5], fila[6]) if p]
        return {
            "id_historial": fila[0],
            "animal": fila[1],
            "especie": fila[2],
            "veterinario": fila[3],
            "nombre_vet": " ".join(partes_vet) if partes_vet else None,
            "medicamento": fila[7],
            "nombre_med": fila[8],
            "fechaAplicacion": fila[9],
            "fechaProxima": fila[10],
            "tipo_evento": fila[11],
            "peso_actual": fila[12],
            "diagnostico_motivo": fila[13],
        }

    def limpiar(self):
        self._id_historial = None
        self._animal = None
        self._veterinario = None
        self._medicamento = None
        self._fechaAplicacion = None
        self._fechaProxima = None
        self._tipo_evento = None
        self._peso_actual = None
        self._diagnostico_motivo = None