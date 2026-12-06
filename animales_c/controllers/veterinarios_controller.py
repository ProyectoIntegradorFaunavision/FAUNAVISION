import os
import sys
import sqlite3
import math
import re

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from models.model_veterinarios import Veterinarios


class VeterinariosController:
    def __init__(self, vista, volver_menu=None):
        self.vista = vista
        self.volver_menu = volver_menu
        self.filas_por_pagina = 15
        self.pagina_actual = 0
        self.orden_actual = "emp_asc"
        self.texto_busqueda = ""
        self.registros_filtrados = []

    def accion_regresar(self):
        if self.volver_menu:
            self.volver_menu()

    def volver(self):
        self.accion_regresar()

    def cargar_datos(self):
        if self.texto_busqueda:
            datos = Veterinarios.filtrar(self.texto_busqueda) or []
        else:
            datos = Veterinarios.mostrar() or []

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
        def clave_emp(r):
            val = str(r[0])
            return (0, int(val)) if val.isdigit() else (1, val.lower())

        if self.orden_actual == "emp_asc":
            return sorted(lista, key=clave_emp)
        if self.orden_actual == "emp_desc":
            return sorted(lista, key=clave_emp, reverse=True)
        if self.orden_actual == "nom_asc":
            return sorted(lista, key=lambda r: str(r[1]).lower())
        if self.orden_actual == "nom_desc":
            return sorted(lista, key=lambda r: str(r[1]).lower(), reverse=True)
        if self.orden_actual == "car_asc":
            return sorted(lista, key=lambda r: str(r[4]).lower())
        if self.orden_actual == "car_desc":
            return sorted(lista, key=lambda r: str(r[4]).lower(), reverse=True)
        return lista

    def cambiar_pagina(self, idx):
        self.pagina_actual = idx
        self._refrescar_tabla()

    def _refrescar_tabla(self):
        total_registros = len(self.registros_filtrados)
        total_paginas = max(1, (total_registros + self.filas_por_pagina - 1) // self.filas_por_pagina)

        if self.pagina_actual > total_paginas - 1:
            self.pagina_actual = max(0, total_paginas - 1)

        inicio = self.pagina_actual * self.filas_por_pagina
        pagina_datos = self.registros_filtrados[inicio : inicio + self.filas_por_pagina]

        filas_render = []
        for i, vet in enumerate(pagina_datos):
            num_global = str(inicio + i + 1)
            valores = [
                num_global,
                str(vet[0]) if len(vet) > 0 and vet[0] is not None else "",
                str(vet[1]) if len(vet) > 1 and vet[1] is not None else "",
                str(vet[2]) if len(vet) > 2 and vet[2] is not None else "",
                str(vet[3]) if len(vet) > 3 and vet[3] is not None else "",
                str(vet[4]) if len(vet) > 4 and vet[4] is not None else "",
            ]
            filas_render.append((valores, vet))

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

    def solicitar_info(self, vet):
        self.vista.abrir_modal_info(vet)

    def solicitar_modificar(self, vet):
        self.vista.abrir_modal_modificar(vet)

    def _validar_formulario(self, datos, modal, validar_duplicado=False):
        emp_str = str(datos.get("num_empleado", "")).strip()
        nombre = str(datos.get("nombre", "")).strip()
        apellido1 = str(datos.get("apellido1", "")).strip()
        apellido2 = str(datos.get("apellido2", "")).strip()
        cargo = str(datos.get("cargo", "")).strip()
        calle = str(datos.get("calle", "")).strip()
        col = str(datos.get("col", "")).strip()
        num_str = str(datos.get("num", "")).strip()
        cp_str = str(datos.get("codigo_postal", "")).strip()
        telefono = str(datos.get("telefono", "")).strip()
        correo = str(datos.get("correo", "")).strip()

        if not all([emp_str, nombre, apellido1, apellido2, cargo, calle, col, num_str, cp_str, telefono, correo]):
            self.vista.mostrar_alerta_figma(
                modal, "Todos los campos son obligatorios."
            )
            return None

        try:
            emp_val = int(emp_str)
            if emp_val <= 0:
                raise ValueError
        except ValueError:
            self.vista.mostrar_alerta_figma(
                modal, "El número de empleado debe ser un entero positivo."
            )
            return None

        try:
            num_val = int(num_str)
            cp_val = int(cp_str)
        except ValueError:
            self.vista.mostrar_alerta_figma(
                modal, "El número exterior y el código postal deben ser numéricos."
            )
            return None

        if not telefono.isdigit():
            self.vista.mostrar_alerta_figma(
                modal, "El teléfono solamente debe contener números."
            )
            return None

        if "@" not in correo or "." not in correo:
            self.vista.mostrar_alerta_figma(
                modal, "El correo electrónico no tiene un formato válido."
            )
            return None

        if validar_duplicado and Veterinarios.buscar(emp_val):
            self.vista.mostrar_alerta_figma(
                modal, f"Ya existe un veterinario con el número de empleado '{emp_val}'."
            )
            return None

        return Veterinarios(
            num_empleado=emp_val,
            nombre=nombre,
            apellido1=apellido1,
            apellido2=apellido2,
            cargo=cargo,
            calle=calle,
            col=col,
            num=num_val,
            codigo_postal=cp_val,
            telefono=telefono,
            correo=correo,
        )

    def guardar_nuevo(self, datos, modal):
        vet = self._validar_formulario(datos, modal, validar_duplicado=True)
        if not vet:
            return

        if vet.insertar():
            modal.destroy()
            self.cargar_datos()
            self.vista.mostrar_alerta_figma(
                self.vista.winfo_toplevel(), "Veterinario agregado correctamente."
            )
        else:
            self.vista.mostrar_alerta_figma(
                modal, "No se pudo guardar. Verifica que el correo no esté duplicado."
            )

    def modificar_veterinario(self, emp_original, datos, modal):
        datos_con_id = dict(datos)
        datos_con_id["num_empleado"] = emp_original
        vet = self._validar_formulario(datos_con_id, modal, validar_duplicado=False)
        if not vet:
            return

        if vet.actualizar():
            modal.destroy()
            self.cargar_datos()
            self.vista.mostrar_alerta_figma(
                self.vista.winfo_toplevel(), "Veterinario actualizado correctamente."
            )
        else:
            self.vista.mostrar_alerta_figma(
                modal, "No se pudo actualizar. Verifica que el correo no esté duplicado."
            )

    def confirmar_eliminar(self, vet):
        emp_id = vet[0]
        nombre_completo = f"{vet[1]} {vet[2]}"

        def ejecutar_borrado():
            try:
                if Veterinarios.eliminar(emp_id):
                    self.cargar_datos()
                    self.vista.mostrar_alerta_figma(
                        self.vista.winfo_toplevel(),
                        "Veterinario eliminado correctamente.",
                    )
                else:
                    self.vista.mostrar_alerta_figma(
                        self.vista.winfo_toplevel(),
                        "No se pudo eliminar el veterinario.",
                    )
            except sqlite3.IntegrityError:
                self.vista.mostrar_alerta_figma(
                    self.vista.winfo_toplevel(),
                    "No se puede eliminar este veterinario porque está asignado a un expediente.",
                )

        self.vista.mostrar_alerta_figma(
            self.vista.winfo_toplevel(),
            f"¿Deseas eliminar al veterinario '{nombre_completo}' (Empleado {emp_id})?",
            tipo="confirmar",
            al_aceptar=ejecutar_borrado,
        )