
from conexionBD import conectar



class Expedientes:
    def __init__(
        self,
        id_historial,
        animal,
        veterinario,
        medicamento,
        fechaAplicacion,
        fechaProxima,
        tipo_evento,
        peso_actual,
        diagnostico_motivo,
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
        # valor_anim = str(self._animal).strip()
        # coincidencias = Especies.filtrar(valor_anim)
        # id_resuelto = None
        
        # if coincidencias:
        #     texto_lower = valor_anim.lower()
        #     encontrado = False

        #     for fila in coincidencias:
        #         if not encontrado:
        #             id_esp = str(fila[0]).strip().lower()
        #             nom_esp = str(fila[1]).strip().lower() if len(fila) > 1 and fila[1] else ""
        #             nom_cie = str(fila[2]).strip().lower() if len(fila) > 2 and fila[2] else ""
        #             if texto_lower in (id_esp, nom_esp, nom_cie):
        #                 id_resuelto = fila[0]
        #                 encontrado = True

        #     if id_resuelto is None and len(coincidencias) == 1:
        #         id_resuelto = coincidencias[0][0]

        # self._especie = int(id_resuelto)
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
    @staticmethod
    def eliminar(criterio):
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute("DELETE FROM expedientes WHERE id_historial = ?", (criterio,))
                conexion.commit()
                return True
            except sqlite3.Error:
                raise
            finally:
                conexion.close()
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
                    e.id_historial,
                    COALESCE(a.codigo, CAST(e.animal AS TEXT)) AS codigo_animal,
                    COALESCE(es.nombre_especie, CAST(a.especie AS TEXT)) AS especie,
                    TRIM(COALESCE(v.nombre, '') || ' ' || COALESCE(v.apellido1, '')) AS veterinario,
                    COALESCE(m.nombre_medicamento, CAST(e.medicamento AS TEXT)) AS medicamento,
                    e.fechaAplicacion,
                    e.fechaProxima,
                    e.tipo_evento,
                    e.peso_actual,
                    e.diagnostico_motivo
                FROM expedientes e
                LEFT JOIN animales_c a ON e.animal = a.codigo
                LEFT JOIN especies es ON a.especie = es.id_especie
                LEFT JOIN veterinarios v ON e.veterinario = v.num_empleado
                LEFT JOIN medicamentos m ON e.medicamento = m.id_medicamento
                """,

            )
            return cursor.fetchall()
        except Exception as error:
            print("Error al mostrar animales:", error)
            return []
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
                       e.medicamento, COALESCE(m.nombre_medicamento, CAST(e.medicamento AS TEXT)),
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

    @staticmethod
    def limpiar(criterio):
        conexion = conectar()
        if conexion:
            try:
                cursor = conexion.cursor()
                cursor.execute("DELETE FROM expedientes WHERE id_historial=?", (criterio,))
                conexion.commit()
                return True
            except sqlite3.Error:
                return False
            finally:
                conexion.close()
        return False


    @staticmethod
    def obtener_especie_por_codigo(codigo_animal):
        codigo = str(codigo_animal or "").strip()
        if not codigo:
            return None
        conexion = conectar()
        if not conexion:
            return None
        try:
            cursor = conexion.cursor()
            cursor.execute(
                """
                SELECT es.nombre_especie
                FROM animales_c a
                JOIN especies es ON a.especie = es.id_especie
                WHERE CAST(a.codigo AS TEXT) = ?
                """,
                (codigo,),
            )
            fila = cursor.fetchone()
            return fila[0] if fila else None
        except sqlite3.Error:
            return None
        finally:
            conexion.close()
