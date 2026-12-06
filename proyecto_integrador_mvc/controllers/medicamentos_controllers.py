import sys
import os
import sqlite3
import math
import re

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from models.model_medicamentos import Medicamentos

class MedicamentosController:
    def __init__(self, vista, volver_menu=None):
        self.vista = vista
        self.volver_menu = volver_menu
        self.filas_por_pagina = 15
        self.pagina_actual = 0
        self.orden_actual = "id_asc"
        self.texto_busqueda = ""
        self.registros_filtrados = []
    
    def volver(self):
        self.accion_regresar()
    
    def accion_regresar(self):
        if self.volver_menu:
            self.volver_menu()

    def cargar_datos(self):
        if self.texto_busqueda:
            datos = Medicamentos.filtrar(self.texto_busqueda) or []
        else:
            datos = Medicamentos.mostrar() or []

        self.registros_filtrados = self._ordenar_registros(list(datos))
        self.pagina_actual = 0
        self._refrescar_tabla()

    def filtrar_tabla(self, texto):
        self.texto_busqueda = str(texto or "").strip()
        self.cargar_datos()

    def aplicar_orden(self, clave_orden):
        self.orden_actual = clave_orden
        if hasattr(self.vista, "cerrar_menu_filtro"):
            self.vista.cerrar_menu_filtro()
        self.registros_filtrados = self._ordenar_registros(self.registros_filtrados)
        self.pagina_actual = 0
        self._refrescar_tabla()

    def _ordenar_registros(self, lista):
        def clave_id(r):
            val = str(r[0])
            return (0, int(val)) if val.isdigit() else (1, val.lower())

        def clave_stock(r):
            try:
                return int(r[4])
            except (ValueError, TypeError):
                return 0

        if self.orden_actual == "id_asc":
            return sorted(lista, key=clave_id)
        if self.orden_actual == "id_desc":
            return sorted(lista, key=clave_id, reverse=True)
        if self.orden_actual == "nom_asc":
            return sorted(lista, key=lambda r: str(r[1]).lower())
        if self.orden_actual == "nom_desc":
            return sorted(lista, key=lambda r: str(r[1]).lower(), reverse=True)
        if self.orden_actual == "stk_asc":
            return sorted(lista, key=clave_stock)
        if self.orden_actual == "stk_desc":
            return sorted(lista, key=clave_stock, reverse=True)
        return lista

    def cambiar_pagina(self, idx):
        self.pagina_actual = idx
        self._refrescar_tabla()

    def _refrescar_tabla(self):
        total_registros = len(self.registros_filtrados)
        total_paginas = max(1, math.ceil(total_registros / self.filas_por_pagina))

        if self.pagina_actual > total_paginas - 1:
            self.pagina_actual = max(0, total_paginas - 1)

        inicio = self.pagina_actual * self.filas_por_pagina
        pagina_datos = self.registros_filtrados[inicio : inicio + self.filas_por_pagina]

        filas_render = []
        for i, med in enumerate(pagina_datos):
            num_global = str(inicio + i + 1)
            valores = [
                num_global,
                str(med[0]) if len(med) > 0 and med[0] is not None else "",
                str(med[1]) if len(med) > 1 and med[1] is not None else "",
                str(med[2]) if len(med) > 2 and med[2] is not None else "",
                str(med[3]) if len(med) > 3 and med[3] is not None else "",
                str(med[4]) if len(med) > 4 and med[4] is not None else "",
            ]
            filas_render.append((valores, med))

        self.vista.registros_filtrados = self.registros_filtrados
        self.vista.pagina_actual = self.pagina_actual

        self.vista.renderizar_filas(filas_render, self.filas_por_pagina)
        if hasattr(self.vista, "construir_paginacion"):
            self.vista.construir_paginacion(
                total_registros=total_registros,
                pagina_actual=self.pagina_actual,
            )


    def solicitar_agregar(self):
        self.vista.abrir_modal_agregar()

    def solicitar_info(self, med):
        self.vista.abrir_modal_info(med)

    def solicitar_modificar(self, med):
        self.vista.abrir_modal_modificar(med)

    def _validar_formulario(self, datos, modal, validar_duplicado=False):
        id_med = str(datos.get("id", "")).strip()
        nombre = str(datos.get("nombre", "")).strip()
        tipo = str(datos.get("tipo", "")).strip()
        laboratorio = str(datos.get("laboratorio", "")).strip()
        stock_str = str(datos.get("stock", "")).strip()
        descripcion = str(datos.get("info", "")).strip()

        if not id_med or not nombre or not tipo or not laboratorio or not stock_str:
            self.vista.mostrar_alerta_figma(
                modal, "Todos los campos principales son obligatorios."
            )
            return None

        try:
            stock_val = int(stock_str)
            if stock_val < 0:
                raise ValueError
        except ValueError:
            self.vista.mostrar_alerta_figma(
                modal, "El stock debe ser un número entero mayor o igual a 0."
            )
            return None

        if validar_duplicado and Medicamentos.buscar(id_med):
            self.vista.mostrar_alerta_figma(
                modal, f"Ya existe un medicamento registrado con el código '{id_med}'."
            )
            return None

        return Medicamentos(
            id_medicamento=id_med,
            nombre_medicamento=nombre,
            tipo=tipo,
            laboratorio=laboratorio,
            stock=stock_val,
            descripcion=descripcion,
        )

    def guardar_nuevo(self, datos, modal):
        med = self._validar_formulario(datos, modal, validar_duplicado=True)
        if not med:
            return

        if med.insertar():
            modal.destroy()
            self.cargar_datos()
            self.vista.mostrar_alerta_figma(
                self.vista.winfo_toplevel(), "Medicamento agregado correctamente."
            )
        else:
            self.vista.mostrar_alerta_figma(
                modal, "No se pudo guardar el medicamento en la base de datos."
            )

    def modificar_medicamento(self, id_original, datos, modal):
        datos_con_id = dict(datos)
        datos_con_id["id"] = id_original
        med = self._validar_formulario(datos_con_id, modal, validar_duplicado=False)
        if not med:
            return

        if med.actualizar():
            modal.destroy()
            self.cargar_datos()
            self.vista.mostrar_alerta_figma(
                self.vista.winfo_toplevel(), "Medicamento actualizado correctamente."
            )
        else:
            self.vista.mostrar_alerta_figma(
                modal, "No se pudo actualizar el medicamento."
            )

    def confirmar_eliminar(self, med):
        id_med = med[0]
        nombre_med = med[1]

        def ejecutar_borrado():
            try:
                if Medicamentos.eliminar(id_med):
                    self.cargar_datos()
                    self.vista.mostrar_alerta_figma(
                        self.vista.winfo_toplevel(),
                        "Medicamento eliminado correctamente.",
                    )
                else:
                    self.vista.mostrar_alerta_figma(
                        self.vista.winfo_toplevel(),
                        "No se pudo eliminar el medicamento.",
                    )
            except sqlite3.IntegrityError:
                self.vista.mostrar_alerta_figma(
                    self.vista.winfo_toplevel(),
                    "No se puede eliminar este medicamento porque está asociado a un expediente.",
                )

        self.vista.mostrar_alerta_figma(
            self.vista.winfo_toplevel(),
            f"¿Deseas eliminar el medicamento '{nombre_med}' ({id_med})?",
            tipo="confirmar",
            al_aceptar=ejecutar_borrado,
        )