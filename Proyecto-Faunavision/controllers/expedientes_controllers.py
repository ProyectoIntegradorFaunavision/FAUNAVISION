import sys
import os
from customtkinter import CTkButton,CTkFrame,CTkEntry,CTkOptionMenu,CTkTextbox,CTkLabel,CTkToplevel
import CTkMessagebox
from tkinter import ttk
import customtkinter as ctk
import math

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from models.model_expediente import Expedientes


class ExpedientesController:
    """Coordina las acciones entre la Vista (CustomTkinter) y el Modelo (Expedientes)."""

    def __init__(self, vista):
        self.vista = vista

    def obtener_registros(self, busqueda=""):
        try:
            return Expedientes.mostrar(busqueda)
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar los expedientes: {e}")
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
        self.vista.abrir_ventana_formulario(
            "Editar Expediente",
            registro=registro,
            on_submit=self._guardar_actualizacion,
        )

    def solicitar_detalle(self, registro):
        try:
            detalle = Expedientes.obtener_detalle(registro[0])
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo consultar el expediente: {e}")
            return

        if not detalle:
            messagebox.showerror("Error", "No se encontró el expediente seleccionado.")
            return

        self.vista.abrir_ventana_detalle(detalle)

    def solicitar_borrar(self, id_historial):
        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Estás seguro de eliminar el expediente con ID {id_historial}?",
        )
        if not confirmar:
            return

        try:
            exp = Expedientes(id_historial=id_historial)
            exp.borrar()
            exp.limpiar()
            self.vista.cargar_datos_tabla(self.vista.entry_buscar.get())
            messagebox.showinfo("Éxito", "Expediente eliminado correctamente.")
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo eliminar: {e}")

    def _validar_y_convertir(self, datos: dict):
        try:
            id_h = int(datos["id_historial"])
            animal = int(datos["animal"])
            vet = int(datos["veterinario"])
            med = int(datos["medicamento"])
            peso = float(datos["peso_actual"])
        except ValueError:
            messagebox.showerror(
                "Error",
                "Verifica que los IDs sean enteros y el peso sea un número válido.",
            )
            return None

        f_apli = datos["fechaAplicacion"]
        f_prox = datos["fechaProxima"]
        t_evento = datos["tipo_evento"]
        diag = datos["diagnostico_motivo"]

        if not f_apli or not f_prox or not t_evento or not diag:
            messagebox.showerror("Error", "Todos los campos de texto son obligatorios.")
            return None

        return Expedientes(id_h, animal, vet, med, f_apli, f_prox, t_evento, peso, diag)

    def _guardar_nuevo(self, datos: dict, ventana):
        exp = self._validar_y_convertir(datos)
        if not exp:
            return

        try:
            exp.agregar()
            ventana.destroy()
            exp.limpiar()
            self.vista.cargar_datos_tabla(self.vista.entry_buscar.get())
            messagebox.showinfo("Éxito", "Expediente añadido correctamente.")
        except sqlite3.IntegrityError as e:
            messagebox.showerror(
                "Error de Integridad",
                f"Verifica que existan el animal, veterinario y medicamento relacionados.\nDetalle: {e}",
            )
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo guardar el expediente: {e}")

    def _guardar_actualizacion(self, datos: dict, ventana):
        exp = self._validar_y_convertir(datos)
        if not exp:
            return

        try:
            exp.actualizar()
            ventana.destroy()
            exp.limpiar()
            self.vista.cargar_datos_tabla(self.vista.entry_buscar.get())
            messagebox.showinfo("Éxito", "Expediente actualizado correctamente.")
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo actualizar: {e}")

    def volver_atras(self):
        print("Volver atrás")

    def navegar_a(self, destino):
        print(f"Navegando a: {destino}")