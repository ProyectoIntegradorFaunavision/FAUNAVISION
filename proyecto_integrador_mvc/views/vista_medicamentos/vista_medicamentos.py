import os
import sys
import tkinter as tk
import customtkinter as ctk
import math
import re

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from controllers.medicamentos_controllers import MedicamentosController

ctk.set_appearance_mode("Light")

VERDE_OLIVA = "#95BA00"
VERDE_OLIVA_HOVER = "#7da000"
VERDE_HEADER_TABLA = "#C5D88A"
VERDE_BORDE_TABLA = "#9BB354"
VERDE_LIMA_BTN = "#A3D900"
VERDE_LIMA_HOVER = "#8AB800"
FONDO_BLANCO = "#FFFFFF"
FONDO_CREMA_MODAL = "#FFFCF4"
NEGRO_BORDE = "#1A1A1A"
T_NEGRO = "#000000"
ROJO_PILDORA = "#FF0000"
ROJO_OSCURO = "#CC0000"
EN_EMERGENTE = ("poppins", 20, "bold")
T_CUERPO = ("poppins", 16, "normal")
C_T_ENTRY = "#A9A9A9"


class VistaMedicamentos(ctk.CTkFrame):
    def __init__(self, master, volver_menu=None, controlador=None):
        super().__init__(master, fg_color=FONDO_BLANCO)
        self.pack(fill="both", expand=True)

        self.controlador = controlador or MedicamentosController(
            self, volver_menu=volver_menu
        )
        self.registros_filtrados=[]
        self.pagina_actual = 0
        self.filas_por_pagina = self.controlador.filas_por_pagina
        self.menu_filtro = None

        self.crear_interfaz()

    def cambiar_pagina(self, idx):
        self.controlador.cambiar_pagina(idx)

    def crear_interfaz(self):
        self.crear_menu_superior()
        self.crear_barra_acciones()
        self.crear_tabla()

    def crear_menu_superior(self):
        self.menuSuperiorFrame = ctk.CTkFrame(self, fg_color=FONDO_BLANCO, height=70)
        self.menuSuperiorFrame.pack(fill="x", padx=30, pady=(15, 10))

        # Botón de Regresar al Menú Principal
        self.btn_Regresar = ctk.CTkButton(
            self.menuSuperiorFrame,
            text="←",
            width=36,
            height=36,
            corner_radius=18,
            fg_color=VERDE_OLIVA,
            hover_color=VERDE_OLIVA_HOVER,
            text_color="#FFFFFF",
            font=("Arial", 16, "bold"),
            command=self.controlador.accion_regresar,
        )
        self.btn_Regresar.pack(side="left", padx=(0, 15), pady=10)

        # Título de la vista
        self.lbl_titulo = ctk.CTkLabel(
            self.menuSuperiorFrame,
            text="Medicamentos",
            font=("Inder", 28, "bold"),
            text_color=T_NEGRO,
        )
        self.lbl_titulo.pack(side="left", padx=(20, 0))

        # Botones de navegación superior
        navegacion = [
            ("Menú", self.controlador.accion_regresar),
            ("Veterinarios", self.ir_veterinarios),
            ("Expediente", self.ir_expediente),
            ("Animales Cautiverio", self.ir_animales),
            ("Especies", self.ir_especie),
        ]

        for texto, funcion_comando in navegacion:
            btn_menuSuperior = ctk.CTkButton(
                self.menuSuperiorFrame,
                text=texto,
                width=50,
                height=30,
                fg_color="transparent",
                font=("Inder", 12, "normal"),
                text_color="#000000",
                hover_color="#EFEFEF",
                command=funcion_comando,
            )
            btn_menuSuperior.pack(side="right", padx=10)

    def ir_veterinarios(self):
        print("Navegando a Veterinarios")

    def ir_expediente(self):
        print("Navegando a Expedientes")

    def ir_animales(self):
        print("Navegando a Animales Cautiverio")

    def ir_especie(self):
        print("Navegando a Especies")

    def crear_barra_acciones(self):
        self.acciones_frame = ctk.CTkFrame(self, fg_color="#FFFFFF")
        self.acciones_frame.pack(fill="x", padx=45, pady=(5, 15))

        self.acciones_frame.grid_columnconfigure(0, weight=1)
        self.acciones_frame.grid_columnconfigure(1, weight=0)
        self.acciones_frame.grid_columnconfigure(2, weight=0)

        # Barra de búsqueda
        self.buscar_contenedor = ctk.CTkFrame(
            self.acciones_frame,
            height=42,
            corner_radius=21,
            fg_color="#FFFFFF",
            border_color="#000000",
            border_width=2,
        )
        self.buscar_contenedor.grid(row=0, column=0, sticky="ew", padx=(0, 10), pady=5)
        self.buscar_contenedor.grid_columnconfigure(0, weight=1)
        self.buscar_contenedor.grid_columnconfigure(1, weight=0)
        self.buscar_contenedor.grid_propagate(False)

        self.entry_buscar = ctk.CTkEntry(
            self.buscar_contenedor,
            placeholder_text="Buscar medicamento, tipo o laboratorio",
            height=36,
            border_width=0,
            fg_color="transparent",
            font=("poppins", 12, "normal"),
            text_color="#111111",
        )
        self.entry_buscar.grid(row=0, column=0, sticky="ew", padx=(14, 4), pady=2)
        self.entry_buscar.bind(
            "<KeyRelease>",
            lambda _e: self.controlador.filtrar_tabla(self.entry_buscar.get()),
        )

        # Icono interno para enviar a buscar
        self.lbl_buscar = ctk.CTkLabel(
            self.buscar_contenedor,
            text="🔍",
            text_color=T_NEGRO,
            font=("poppins", 15, "normal"),
        )
        self.lbl_buscar.grid(row=0, column=1, padx=(0, 15), pady=4)

        # Botón Filtro
        self.btn_filtro = ctk.CTkButton(
            self.acciones_frame,
            text="☰",
            width=42,
            height=42,
            corner_radius=8,
            fg_color="#FFFFFF",
            hover_color="#F2F2F2",
            text_color="#111111",
            font=("poppins", 20, "normal"),
            command=self.toggle_menu_filtro,
        )
        self.btn_filtro.grid(row=0, column=1, padx=(0, 10), pady=5)

        # Botón Añadir Medicamento
        self.btn_añadir = ctk.CTkButton(
            self.acciones_frame,
            text="Añadir Medicamento",
            width=180,
            height=42,
            corner_radius=21,
            fg_color="#95A330",
            hover_color="#6D8927",
            font=("Poppins", 12, "bold"),
            command=self.controlador.solicitar_agregar,
        )
        self.btn_añadir.grid(row=0, column=2, sticky="ew", padx=(0, 0), pady=5)

    def crear_tabla(self):
        self.tabla_medicamentos = tk.Frame(
            self,
            bg=VERDE_BORDE_TABLA,
            bd=0,
            highlightthickness=2,
            highlightbackground=VERDE_BORDE_TABLA,
        )
        self.tabla_medicamentos.pack(fill="both", expand=True, padx=45, pady=(0, 10))

        self.titulos_tabla = tk.Frame(
            self.tabla_medicamentos,
            bg=VERDE_HEADER_TABLA,
            height=40,
        )
        self.titulos_tabla.pack(fill="x", pady=(0, 1))
        self.titulos_tabla.pack_propagate(False)

        self.pesos_columnas = [1, 2, 3, 2, 3, 2, 2]
        encabezados = [
            "N°",
            "Código",
            "Nombre",
            "Tipo",
            "Laboratorio",
            "Stock",
            "Acciones",
        ]

        for col_idx, texto in enumerate(encabezados):
            self.titulos_tabla.grid_columnconfigure(
                col_idx, weight=self.pesos_columnas[col_idx], uniform="col"
            )
            self.titulos_tabla.grid_rowconfigure(0, weight=1)
            lbl = tk.Label(
                self.titulos_tabla,
                text=texto,
                font=("poppins", 14, "bold"),
                fg="#111111",
                bg=VERDE_HEADER_TABLA,
                anchor="w" if col_idx > 0 else "center",
            )
            lbl.grid(row=0, column=col_idx, sticky="ew", padx=10)

        self.cuerpo_tabla = tk.Frame(self.tabla_medicamentos, bg=VERDE_BORDE_TABLA)
        self.cuerpo_tabla.pack(fill="both", expand=True)

        self.filas_widgets = []
        for r in range(self.filas_por_pagina):
            self.cuerpo_tabla.grid_rowconfigure(r, weight=1)
            self.cuerpo_tabla.grid_columnconfigure(0, weight=1)

            fila_frame = tk.Frame(self.cuerpo_tabla, bg=FONDO_BLANCO)
            fila_frame.grid(
                row=r,
                column=0,
                sticky="nsew",
                pady=(0, 1 if r < self.filas_por_pagina - 1 else 0),
            )

            celdas = []
            for c in range(len(self.pesos_columnas)):
                fila_frame.grid_columnconfigure(
                    c, weight=self.pesos_columnas[c], uniform="col"
                )
                fila_frame.grid_rowconfigure(0, weight=1)

                if c == len(self.pesos_columnas) - 1:
                    acciones_celda = tk.Frame(fila_frame, bg=FONDO_BLANCO)
                    acciones_celda.grid(row=0, column=c, sticky="ew", padx=6)

                    btn_ver = ctk.CTkButton(
                        acciones_celda,
                        text="👁",
                        width=28,
                        height=15,
                        font=("poppins", 15, "normal"),
                        fg_color="transparent",
                        hover_color="#EFEFEF",
                        text_color=T_NEGRO,
                        corner_radius=8,
                        cursor="hand2",
                    )

                    btn_editar = ctk.CTkButton(
                        acciones_celda,
                        text="✏",
                        width=28,
                        height=18,
                        font=("poppins", 15, "normal"),
                        fg_color="transparent",
                        hover_color="#6D8927",
                        text_color=T_NEGRO,
                        corner_radius=8,
                        cursor="hand2",
                    )

                    btn_eliminar = ctk.CTkButton(
                        acciones_celda,
                        text="🗑",
                        width=24,
                        height=18,
                        font=("poppins", 15, "normal"),
                        fg_color="transparent",
                        hover_color=ROJO_PILDORA,
                        text_color=T_NEGRO,
                        corner_radius=8,
                        cursor="hand2",
                    )

                    celdas.append(
                        {
                            "frame": acciones_celda,
                            "ver": btn_ver,
                            "editar": btn_editar,
                            "eliminar": btn_eliminar,
                        }
                    )
                else:
                    lbl = tk.Label(
                        fila_frame,
                        text="",
                        font=("Poppins", 14),
                        fg="#111111",
                        bg=FONDO_BLANCO,
                        anchor="w" if c > 0 else "center",
                    )
                    lbl.grid(row=0, column=c, sticky="ew", padx=10)
                    celdas.append(lbl)

            self.filas_widgets.append(celdas)

        # Contenedor de Paginación
        self.paginacion_frame = ctk.CTkFrame(self, fg_color="transparent", height=40)
        self.paginacion_frame.pack(pady=(5, 10))

        self.controlador.cargar_datos()
        self.puntos_btn = []

    # ================= MÉTODOS DE INTERACCIÓN CON EL CONTROLADOR =================

    def cerrar_menu_filtro(self):
        if self.menu_filtro and self.menu_filtro.winfo_exists():
            self.menu_filtro.destroy()
            self.menu_filtro = None

    def toggle_menu_filtro(self):
        if self.menu_filtro and self.menu_filtro.winfo_exists():
            self.cerrar_menu_filtro()
            return

        self.menu_filtro = ctk.CTkFrame(
            self,
            fg_color=FONDO_BLANCO,
            border_color=NEGRO_BORDE,
            border_width=2,
            corner_radius=14,
        )

        opciones = [
            ("Código: Ascendente (1 → 9)", "id_asc"),
            ("Código: Descendente (9 → 1)", "id_desc"),
            ("Nombre: A → Z", "nom_asc"),
            ("Nombre: Z → A", "nom_desc"),
            ("Stock: Menor a Mayor", "stk_asc"),
            ("Stock: Mayor a Menor", "stk_desc"),
        ]

        for texto, clave in opciones:
            activo = getattr(self.controlador, "orden_actual", None) == clave
            btn = ctk.CTkButton(
                self.menu_filtro,
                text=texto,
                width=235,
                height=32,
                corner_radius=8,
                anchor="w",
                fg_color=VERDE_HEADER_TABLA if activo else FONDO_BLANCO,
                hover_color="#EEF5D8",
                text_color="#111111",
                font=("poppins", 13, "bold" if activo else "normal"),
                command=lambda c=clave: self.controlador.aplicar_orden(c),
            )
            btn.pack(padx=8, pady=4)

        self.update_idletasks()
        y_debajo_barra = (
            self.acciones_frame.winfo_y() + self.acciones_frame.winfo_height() + 4
        )
        self.menu_filtro.place(relx=1.0, x=-235, y=y_debajo_barra, anchor="ne")
        self.menu_filtro.lift()

    def actualizar_indicador_pagina(self, idx_activa):
        for i, b in enumerate(self.puntos_btn):
            b.configure(fg_color="#84A91C" if i == idx_activa else "#757575")

    def renderizar_filas(self, filas_render, total_filas):
        for idx_fila in range(total_filas):
            celdas = self.filas_widgets[idx_fila]
            acciones = celdas[6]

            if idx_fila < len(filas_render):
                valores, med = filas_render[idx_fila]
                for c_idx, val in enumerate(valores):
                    celdas[c_idx].configure(text=val, font=("Poppins", 14))

                acciones["ver"].pack(side="left", padx=(0, 2))
                acciones["editar"].pack(side="left", padx=(0, 2))
                acciones["eliminar"].pack(side="left")

                acciones["ver"].configure(
                    command=lambda m=med: self.controlador.solicitar_info(m)
                )
                acciones["editar"].configure(
                    command=lambda m=med: self.controlador.solicitar_modificar(m)
                )
                acciones["eliminar"].configure(
                    command=lambda m=med: self.controlador.confirmar_eliminar(m)
                )
            else:
                for c_idx in range(6):
                    celdas[c_idx].configure(text="", font=("Poppins", 15))

                acciones["ver"].pack_forget()
                acciones["editar"].pack_forget()
                acciones["eliminar"].pack_forget()

    # ================= VENTANAS EMERGENTES (IGUALES A ANIMALES) =================

    def ventanaEmergente(self, padre, ancho, alto, titulo="Medicamentos"):
        ventana = ctk.CTkToplevel(padre)
        ventana.title(titulo)

        ventana.pack_propagate(False)
        ventana.grid_propagate(False)
        ventana.minsize(ancho, alto)
        ventana.maxsize(ancho, alto)
        ventana.resizable(False, False)

        raiz = self.winfo_toplevel()
        raiz.update_idletasks()
        x = int(raiz.winfo_rootx() + (raiz.winfo_width() // 2) - (ancho // 2))
        y = int(raiz.winfo_rooty() + (raiz.winfo_height() // 2) - (alto // 2))
        x = max(0, x)
        y = max(0, y)

        ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
        ventana.after(50, lambda: ventana.geometry(f"{ancho}x{alto}+{x}+{y}"))
        ventana.configure(fg_color=FONDO_CREMA_MODAL)
        ventana.lift()
        ventana.grab_set()
        return ventana

    def mostrar_alerta_figma(self, padre, mensaje, tipo="info", al_aceptar=None):
        alerta = self.ventanaEmergente(padre, 400, 200, "Aviso")

        lbl = ctk.CTkLabel(
            alerta,
            text=mensaje,
            font=T_CUERPO,
            text_color=T_NEGRO,
            wraplength=340,
            justify="center",
        )
        lbl.pack(expand=True, padx=24, pady=(24, 10))

        btns = ctk.CTkFrame(alerta, fg_color="transparent")
        btns.pack(pady=(0, 20))

        def aceptar():
            alerta.destroy()
            if al_aceptar:
                al_aceptar()

        ctk.CTkButton(
            btns,
            text="Aceptar",
            font=T_CUERPO,
            text_color=T_NEGRO,
            fg_color=VERDE_LIMA_BTN,
            hover_color=VERDE_LIMA_HOVER,
            corner_radius=20,
            width=110,
            command=aceptar,
        ).pack(side="left", padx=10)

        if tipo == "confirmar":
            ctk.CTkButton(
                btns,
                text="Cancelar",
                font=T_CUERPO,
                fg_color="transparent",
                border_width=2,
                border_color=ROJO_OSCURO,
                text_color=T_NEGRO,
                corner_radius=20,
                width=110,
                command=alerta.destroy,
            ).pack(side="left", padx=10)

    def _construir_formulario_modal(
        self, modal, titulo_modal, subtitulo_modal, valores=None, modo="agregar"
        ):
        frameCabeza = ctk.CTkFrame(modal, fg_color="transparent")
        frameCabeza.pack(fill="x", padx=10, pady=10)
        frameCabeza.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frameCabeza,
            text=titulo_modal,
            font=EN_EMERGENTE,
            text_color=T_NEGRO,
        ).grid(row=0, column=0, pady=(5, 2))

        ctk.CTkLabel(
            frameCabeza,
            text=subtitulo_modal,
            font=("poppins", 15, "normal"),
            text_color=T_NEGRO,
        ).grid(row=1, column=0, pady=(0, 5))

        frameCampos = ctk.CTkFrame(modal, fg_color="transparent")
        frameCampos.pack(fill="x", padx=10, pady=10)

        frameObservaciones = ctk.CTkFrame(modal, fg_color="transparent")
        frameObservaciones.pack(fill="both", expand=True, padx=10, pady=10)

        v = valores or ("", "", "", "", "", "")
        solo_lectura = modo == "info"
        bloquear_id = modo in ("info", "modificar")

        def crear_campo(label_txt, placeholder, valor, row, col, bloqueado=False):
            lbl = ctk.CTkLabel(
                frameCampos,
                text=label_txt,
                font=T_CUERPO,
                text_color=T_NEGRO,
            )
            lbl.grid(row=row, column=col, pady=5, padx=(15, 3), sticky="e")

            ent = ctk.CTkEntry(
                frameCampos,
                placeholder_text=placeholder if not bloqueado else "",
                font=T_CUERPO,
                placeholder_text_color=C_T_ENTRY,
                fg_color="#FFFFFF",
                text_color=T_NEGRO,
            )
            ent.grid(row=row, column=col + 1, pady=5, padx=(15, 3))
            if valor != "":
                ent.insert(0, str(valor))
            if bloqueado:
                ent.configure(state="disabled")
            return ent

        e_id = crear_campo("Código:", "MED01", v[0], row=0, col=0, bloqueado=bloquear_id)
        e_nombre = crear_campo(
            "Nombre:", "Ivermectina", v[1], row=0, col=2, bloqueado=solo_lectura
        )
        e_tipo = crear_campo(
            "Tipo:", "Antiparasitario", v[2], row=1, col=0, bloqueado=solo_lectura
        )
        e_lab = crear_campo(
            "Laboratorio:", "Bayer", v[3], row=1, col=2, bloqueado=solo_lectura
        )
        e_stock = crear_campo(
            "Stock:", "25", v[4], row=2, col=0, bloqueado=solo_lectura
        )

        if modo == "agregar":
            e_id.focus()

        lbl_desc = ctk.CTkLabel(
            frameObservaciones,
            text="Escribe una descripción breve:" if not solo_lectura else "Descripción:",
            font=T_CUERPO,
            text_color=T_NEGRO,
        )
        lbl_desc.pack(anchor="w", padx=4, pady=(0, 4))

        txt_desc = ctk.CTkTextbox(
            frameObservaciones,
            corner_radius=12,
            border_width=2,
            height=45,
            font=T_CUERPO,
            fg_color="#FFFFFF",
            text_color=T_NEGRO,
        )
        txt_desc.pack(fill="both", expand=True)
        if v[5]:
            txt_desc.insert("1.0", str(v[5]))
        elif solo_lectura:
            txt_desc.insert("1.0", "Sin descripción")

        if solo_lectura:
            txt_desc.configure(state="disabled")

        return e_id, e_nombre, e_tipo, e_lab, e_stock, txt_desc

    @staticmethod
    def _extraer_datos_formulario(e_id, e_nombre, e_tipo, e_lab, e_stock, txt_desc):
        return {
            "id": e_id.get(),
            "nombre": e_nombre.get(),
            "tipo": e_tipo.get(),
            "laboratorio": e_lab.get(),
            "stock": e_stock.get(),
            "info": txt_desc.get("1.0", "end"),
        }

    def abrir_modal_agregar(self):
        modal = self.ventanaEmergente(self.winfo_toplevel(), 530, 450, "Añadir nuevo Medicamento")
        widgets = self._construir_formulario_modal(
            modal, "Añadir", "Nuevo medicamento en inventario", modo="agregar"
        )

        frameBotones = ctk.CTkFrame(modal, fg_color="transparent")
        frameBotones.pack(fill="x", padx=14, pady=(6, 12))
        frameBotones.grid_columnconfigure(0, weight=1)
        frameBotones.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            frameBotones,
            text="Guardar",
            font=T_CUERPO,
            text_color=T_NEGRO,
            fg_color=VERDE_LIMA_BTN,
            hover_color=VERDE_LIMA_HOVER,
            corner_radius=20,
            command=lambda: self.controlador.guardar_nuevo(
                self._extraer_datos_formulario(*widgets), modal
            ),
        ).grid(row=0, column=0, padx=(0, 8), sticky="e")

        ctk.CTkButton(
            frameBotones,
            text="Cancelar",
            font=T_CUERPO,
            fg_color="transparent",
            border_width=2,
            border_color=ROJO_OSCURO,
            text_color=T_NEGRO,
            corner_radius=20,
            command=modal.destroy,
        ).grid(row=0, column=1, padx=(8, 0), sticky="w")

    def abrir_modal_info(self, med):
        modal = self.ventanaEmergente(self.winfo_toplevel(), 530, 450, "Información del Medicamento")
        self._construir_formulario_modal(
            modal, "Información", f"Detalle del medicamento: {med[0]}", valores=med, modo="info"
        )

        frameBotones = ctk.CTkFrame(modal, fg_color="transparent")
        frameBotones.pack(fill="x", padx=14, pady=(6, 12))
        frameBotones.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(
            frameBotones,
            text="Cerrar",
            font=T_CUERPO,
            text_color=T_NEGRO,
            fg_color=VERDE_LIMA_BTN,
            hover_color=VERDE_LIMA_HOVER,
            corner_radius=20,
            command=modal.destroy,
        ).grid(row=0, column=0, pady=(2, 0))

    def abrir_modal_modificar(self, med):
        modal = self.ventanaEmergente(self.winfo_toplevel(), 530, 450, "Modificar Medicamento")
        widgets = self._construir_formulario_modal(
            modal, "Modificar", f"Editar medicamento: {med[0]}", valores=med, modo="modificar"
        )

        frameBotones = ctk.CTkFrame(modal, fg_color="transparent")
        frameBotones.pack(fill="x", padx=14, pady=(6, 12))
        frameBotones.grid_columnconfigure(0, weight=1)
        frameBotones.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            frameBotones,
            text="Guardar",
            font=T_CUERPO,
            text_color=T_NEGRO,
            fg_color=VERDE_LIMA_BTN,
            hover_color=VERDE_LIMA_HOVER,
            corner_radius=20,
            command=lambda: self.controlador.modificar_medicamento(
                med[0], self._extraer_datos_formulario(*widgets), modal
            ),
        ).grid(row=0, column=0, padx=(0, 8), sticky="e")

        ctk.CTkButton(
            frameBotones,
            text="Cancelar",
            font=T_CUERPO,
            fg_color="transparent",
            border_width=2,
            border_color=ROJO_OSCURO,
            text_color=T_NEGRO,
            corner_radius=20,
            command=modal.destroy,
        ).grid(row=0, column=1, padx=(8, 0), sticky="w")

    def cambiar_pagina(self, idx):
        self.controlador.cambiar_pagina(idx)

    def construir_paginacion(self, total_registros=None, pagina_actual=None):
        for widget in self.paginacion_frame.winfo_children():
            widget.destroy()

        registros = (
            self.registros_filtrados
            if total_registros is None
            else [None] * total_registros
        )
        if pagina_actual is not None:
            self.pagina_actual = pagina_actual

        total_paginas = max(1, math.ceil(len(registros) / self.filas_por_pagina))

        if self.pagina_actual > total_paginas - 1:
            self.pagina_actual = max(0, total_paginas - 1)

        if total_paginas <= 1:
            return

        ESTILO_BTN = {
            "width": 30,
            "height": 30,
            "corner_radius": 15,
            "font": ("Poppins", 11, "bold"),
        }

        btn_anterior = ctk.CTkButton(
            self.paginacion_frame,
            text="<",
            fg_color="#757575" if self.pagina_actual > 0 else "#D3D3D3",
            hover_color=VERDE_OLIVA if self.pagina_actual > 0 else "#D3D3D3",
            state="normal" if self.pagina_actual > 0 else "disabled",
            command=lambda: self.cambiar_pagina(self.pagina_actual - 1),
            **ESTILO_BTN,
        )
        btn_anterior.pack(side="left", padx=2)

        rango_visible = 2
        paginas_a_mostrar = {0, total_paginas - 1}

        for i in range(
            max(0, self.pagina_actual - rango_visible),
            min(total_paginas, self.pagina_actual + rango_visible + 1),
        ):
            paginas_a_mostrar.add(i)

        paginas_ordenadas = sorted(paginas_a_mostrar)

        ultimo_idx = -1
        for p in paginas_ordenadas:
            if ultimo_idx != -1 and p - ultimo_idx > 1:
                lbl_puntos = ctk.CTkLabel(
                    self.paginacion_frame,
                    text="...",
                    font=("Poppins", 12, "bold"),
                    text_color="#555555",
                )
                lbl_puntos.pack(side="left", padx=4)

            es_actual = p == self.pagina_actual
            btn_p = ctk.CTkButton(
                self.paginacion_frame,
                text=str(p + 1),
                fg_color="#84A91C" if es_actual else "#757575",
                hover_color=VERDE_OLIVA,
                command=lambda idx=p: self.cambiar_pagina(idx),
                **ESTILO_BTN,
            )
            btn_p.pack(side="left", padx=2)
            ultimo_idx = p

        btn_siguiente = ctk.CTkButton(
            self.paginacion_frame,
            text=">",
            fg_color=(
                "#757575" if self.pagina_actual < total_paginas - 1 else "#D3D3D3"
            ),
            hover_color=(
                VERDE_OLIVA if self.pagina_actual < total_paginas - 1 else "#D3D3D3"
            ),
            state="normal" if self.pagina_actual < total_paginas - 1 else "disabled",
            command=lambda: self.cambiar_pagina(self.pagina_actual + 1),
            **ESTILO_BTN,
        )
        btn_siguiente.pack(side="left", padx=2)

if __name__ == "__main__":
    app = ctk.CTk()
    app.title("Parque Ecológico El Tecuán - Medicamentos")
    app.geometry("1280x760")
    VistaMedicamentos(app)
    app.mainloop()