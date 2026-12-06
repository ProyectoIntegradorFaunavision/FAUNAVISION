import sys
import os
import re
import sqlite3
import CTkMessagebox
import math


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from models.model_expediente import Expedientes


class ExpedientesController:
    PATRON_FECHA = re.compile(r"^\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])$")

    def __init__(self, vista, volver_menu=None):
        self.vista = vista
        self.filas_por_pagina = 15
        self.pagina_actual = 0
        self.volver_menu = volver_menu
        self.orden_actual = "id_asc"
        self.texto_busqueda = ""
        self.registros_filtrados = []

    def _alerta(self, titulo, mensaje, icon="info"):
        CTkMessagebox.CTkMessagebox(title=titulo, message=mensaje, icon=icon)

    def obtener_registros(self, busqueda=""):
        try:
            self.texto_busqueda = busqueda or ""
            registros = Expedientes.mostrar() or []
            termino = self.texto_busqueda.strip().lower()
            if not termino:
                filtrados = registros
            else:
                filtrados = [
                    fila
                    for fila in registros
                    if any(termino in str(campo).lower() for campo in fila)
                ]
            self.registros_filtrados = self._ordenar_registros(list(filtrados))
            return self.registros_filtrados
        except sqlite3.Error as e:
            self._alerta("Error", f"No se pudieron cargar los expedientes: {e}", "cancel")
            self.registros_filtrados = []
            return []
    def buscar_expedientes(self, texto):
        registros = self.obtener_registros(texto)
        self.vista.renderizar_registros(registros)

    def solicitar_agregar(self):
        self.vista.abrir_ventana_formulario(
            "Añadir Expediente",
            on_submit=self._guardar_nuevo,
        )

    def solicitar_editar(self, registro):
        # Buscamos el detalle para obtener los IDs reales (veterinario, medicamento, animal)
        # en lugar del nombre concatenado que regresa mostrar()
        try:
            detalle = Expedientes.obtener_detalle(registro[0])
        except sqlite3.Error as e:
            self._alerta("Error", f"No se pudo cargar el expediente para editar: {e}", "cancel")
            return

        datos_edicion = detalle if detalle else registro
        self.vista.abrir_ventana_formulario(
            "Editar Expediente",
            registro=datos_edicion,
            on_submit=self._guardar_actualizacion,
        )

    def solicitar_detalle(self, registro):
        try:
            detalle = Expedientes.obtener_detalle(registro[0])
        except sqlite3.Error as e:
            self._alerta("Error", f"No se pudo consultar el expediente: {e}", "cancel")
            return

        if not detalle:
            self._alerta("Error", "No se encontró el expediente seleccionado.", "warning")
            return

        self.vista.abrir_ventana_detalle(detalle)

    def solicitar_borrar(self, id_historial):
        msg = CTkMessagebox.CTkMessagebox(
            title="Confirmar eliminación",
            message=f"¿Estás seguro de eliminar el expediente con ID {id_historial}?",
            icon="question",
            option_1="Cancelar",
            option_2="Aceptar",
        )
        if msg.get() != "Aceptar":
            return

        try:
            Expedientes.eliminar(id_historial)
            self.vista.cargar_datos_tabla(self.vista.entry_buscar.get())
            self._alerta("Éxito", "Expediente eliminado correctamente.", "check")
        except sqlite3.Error as e:
            self._alerta("Error", f"No se pudo eliminar: {e}", "cancel")

    def _validar_y_convertir(self, datos: dict):
        try:
            id_h = int(str(datos["id_historial"]).strip())
            peso = float(str(datos["peso_actual"]).strip().replace(",", "."))
            if peso <= 0:
                raise ValueError
        except ValueError:
            self._alerta(
                "Error",
                "Verifica que el ID Historial sea un número entero y el peso sea un número mayor a 0.",
                "warning",
            )
            return None

        animal = str(datos.get("animal", "")).strip()
        vet = str(datos.get("veterinario", "")).strip()
        med = str(datos.get("medicamento", "")).strip()
        f_apli = str(datos.get("fechaAplicacion", "")).strip()
        f_prox = str(datos.get("fechaProxima", "")).strip()
        t_evento = str(datos.get("tipo_evento", "")).strip()
        diag = str(datos.get("diagnostico_motivo", "")).strip()

        if not all([animal, vet, med, f_apli, f_prox, t_evento, diag]):
            self._alerta(
                "Error",
                "Todos los campos son obligatorios.",
                "warning",
            )
            return None

        if not (
            self.PATRON_FECHA.fullmatch(f_apli)
            and self.PATRON_FECHA.fullmatch(f_prox)
        ):
            self._alerta(
                "Error",
                "Verifica que las fechas tengan el formato AAAA-MM-DD.",
                "warning",
            )
            return None

        return Expedientes(
            id_h, animal, vet, med, f_apli, f_prox, t_evento, peso, diag
        )

    def _guardar_nuevo(self, datos: dict, ventana):
        exp = self._validar_y_convertir(datos)
        if not exp:
            return

        try:
            exp.agregar()
            ventana.destroy()
            self.vista.cargar_datos_tabla(self.vista.entry_buscar.get())
            self._alerta("Éxito", "Expediente añadido correctamente.", "check")
        except sqlite3.IntegrityError as e:
            self._alerta(
                "Error de Integridad",
                f"Verifica que existan el animal, veterinario y medicamento relacionados.\nDetalle: {e}",
                "cancel",
            )
        except sqlite3.Error as e:
            self._alerta("Error", f"No se pudo guardar el expediente: {e}", "cancel")

    def _guardar_actualizacion(self, datos: dict, ventana):
        exp = self._validar_y_convertir(datos)
        if not exp:
            return

        try:
            exp.actualizar()
            ventana.destroy()
            self.vista.cargar_datos_tabla(self.vista.entry_buscar.get())
            self._alerta("Éxito", "Expediente actualizado correctamente.", "check")
        except sqlite3.Error as e:
            self._alerta("Error", f"No se pudo actualizar: {e}", "cancel")

    def volver_atras(self):
        if self.volver_menu:
            self.volver_menu()
        else:
            print("Volver atrás")

    def navegar_a(self, destino):
        print(f"Navegando a: {destino}")


    def aplicar_orden(self, clave_orden):
        self.orden_actual = clave_orden
        if hasattr(self.vista, "cerrar_menu_filtro"):
            self.vista.cerrar_menu_filtro()

        if not self.registros_filtrados:
            self.obtener_registros(self.texto_busqueda)

        self.registros_filtrados = self._ordenar_registros(self.registros_filtrados)
        self.pagina_actual = 0
        self._refrescar_tabla()

    def _ordenar_registros(self, lista):
        def clave_id(r):
            val = str(r[0])
            return (0, int(val)) if val.isdigit() else (1, val.lower())

        if self.orden_actual == "id_asc":
            return sorted(lista, key=clave_id)
        if self.orden_actual == "id_desc":
            return sorted(lista, key=clave_id, reverse=True)
        if self.orden_actual == "esp_asc":
            return sorted(lista, key=lambda r: str(r[2]).lower())
        if self.orden_actual == "esp_desc":
            return sorted(lista, key=lambda r: str(r[2]).lower(), reverse=True)
        if self.orden_actual == "faplic_asc":
            return sorted(lista, key=lambda r: str(r[5]).lower().strip())
        if self.orden_actual == "faplic_desc":
            return sorted(lista, key=lambda r: str(r[5]).lower().strip(), reverse=True)
        if self.orden_actual == "fprox_asc":
            return sorted(lista, key=lambda r: str(r[6]).lower().strip())
        if self.orden_actual == "fprox_desc":
            return sorted(lista, key=lambda r: str(r[6]).lower().strip(), reverse=True)
        return lista

    def _refrescar_tabla(self):
        total_registros = len(self.registros_filtrados)
        total_paginas = max(1, math.ceil(total_registros / self.filas_por_pagina))

        if self.pagina_actual > total_paginas - 1:
            self.pagina_actual = max(0, total_paginas - 1)

        self.vista.registros_filtrados = list(self.registros_filtrados)
        self.vista.pagina_actual = self.pagina_actual

        self.vista.renderizar_filas(self.registros_filtrados, self.filas_por_pagina)
        if hasattr(self.vista, "construir_paginacion"):
            self.vista.construir_paginacion(
                total_registros=total_registros,
                pagina_actual=self.pagina_actual,
            )
    def obtener_especie_por_animal(self, codigo_animal):
        if hasattr(Expedientes, "obtener_especie_por_codigo"):
            return Expedientes.obtener_especie_por_codigo(codigo_animal)
        return None