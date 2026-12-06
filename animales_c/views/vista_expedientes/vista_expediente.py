import sys
import os
import math
import tkinter as tk
import customtkinter as ctk

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from controllers.expedientes_controllers import ExpedientesController

ctk.set_appearance_mode("Light")

VERDE_OLIVA = "#84A91C"
VERDE_HEADER_TABLA = "#C5D88A"
VERDE_BORDE_TABLA = "#9BB354"
VERDE_LIMA_BTN = "#A3D900"
VERDE_LIMA_HOVER = "#8AB800"
FONDO_BLANCO = "#FFFFFF"
FONDO_CREMA_MODAL = "#FBF8F1"
BORDE_CAFE_OSCURO = "#3B2618"
ROJO_PILDORA = "#FF0000"
ROJO_OSCURO = "#CC0000"
T_NEGRO = "#000000"
EN_EMERGENTE = ("poppins", 20, "bold")
T_CUERPO = ("poppins", 15, "normal")
C_T_ENTRY = "#A9A9A9"
NEGRO_BORDE = "#1A1A1A"


class ExpedientesApp(ctk.CTkFrame):
    def __init__(self, master, controller=None, volver_menu=None):
        super().__init__(master, fg_color=FONDO_BLANCO)
        self.pack(fill="both", expand=True)
        self.volver_menu = volver_menu

        if controller is not None:
            self.controller = controller
        else:
            try:
                self.controller = ExpedientesController(self, volver_menu=volver_menu)
            except TypeError:
                self.controller = ExpedientesController(self)

        self.registros_filtrados = []
        self.pagina_actual = 0
        self.filas_por_pagina = 15

        self.crear_interfaz()

        if self.controller:
            self.cargar_datos_tabla()

    def set_controller(self, controller):
        self.controller = controller
        self.cargar_datos_tabla()

    def _volver_menu(self):
        if self.volver_menu:
            self.volver_menu()
        elif self.controller and hasattr(self.controller, "volver_atras"):
            self.controller.volver_atras()

    def crear_interfaz(self):
        self.crear_menu_superior()
        self.crear_barra_acciones()
        self.crear_tabla()

    def crear_menu_superior(self):
        self.menuSuperiorFrame = ctk.CTkFrame(self, fg_color=FONDO_BLANCO, height=70)
        self.menuSuperiorFrame.pack(fill="x", padx=30, pady=(15, 10))

        self.btn_Regresar = ctk.CTkButton(
            self.menuSuperiorFrame,
            text="←",
            width=36,
            height=36,
            corner_radius=18,
            fg_color="#95BA00",
            hover_color="#7da000",
            text_color="#FFFFFF",
            font=("", 16, "bold"),
            command=self._volver_menu,
        )
        self.btn_Regresar.pack(side="left", padx=(0, 15), pady=10)

        self.lbl_titulo = ctk.CTkLabel(
            self.menuSuperiorFrame,
            text="Expedientes",
            font=("Inder", 30, "bold"),
            text_color=T_NEGRO,
        )
        self.lbl_titulo.pack(side="left", padx=(25, 0))

        navegacion = [
            ("Menú", self._volver_menu),
            ("Veterinarios", lambda: self._navegar("Veterinarios")),
            ("Medicamentos", lambda: self._navegar("Medicamentos")),
            ("Animales Cautiverio", lambda: self._navegar("Animales Cautiverio")),
            ("Especies", lambda: self._navegar("Especies")),
        ]

        for texto, funcion_comando in navegacion:
            btn_menuSuperior = ctk.CTkButton(
                self.menuSuperiorFrame,
                text=texto,
                width=50,
                height=30,
                fg_color="transparent",
                font=("Inder", 12, "normal"),
                text_color=T_NEGRO,
                hover_color="#EFEFEF",
                command=funcion_comando,
            )
            btn_menuSuperior.pack(side="right", padx=10)

    def _navegar(self, destino):
        if self.controller and hasattr(self.controller, "navegar_a"):
            self.controller.navegar_a(destino)

    def crear_barra_acciones(self):
        self.acciones_frame = ctk.CTkFrame(self, fg_color=FONDO_BLANCO)
        self.acciones_frame.pack(fill="x", padx=45, pady=(5, 15))

        self.acciones_frame.grid_columnconfigure(0, weight=1)
        self.acciones_frame.grid_columnconfigure(1, weight=0)

        self.buscar_contenedor = ctk.CTkFrame(
            self.acciones_frame,
            height=42,
            corner_radius=21,
            fg_color=FONDO_BLANCO,
            border_color=T_NEGRO,
            border_width=2,
        )
        self.buscar_contenedor.grid(row=0, column=0, sticky="ew", padx=(0, 10), pady=5)
        self.buscar_contenedor.grid_columnconfigure(0, weight=1)
        self.buscar_contenedor.grid_columnconfigure(1, weight=0)
        self.buscar_contenedor.grid_propagate(False)

        self.entry_buscar = ctk.CTkEntry(
            self.buscar_contenedor,
            placeholder_text="Buscar por tipo de evento, diagnóstico o ID",
            height=36,
            border_width=0,
            fg_color="transparent",
            font=("poppins", 12, "normal"),
            text_color="#111111",
        )
        self.entry_buscar.grid(row=0, column=0, sticky="ew", padx=(14, 4), pady=2)
        self.entry_buscar.bind("<KeyRelease>", self._on_buscar)

        self.lbl_buscar = ctk.CTkLabel(
            self.buscar_contenedor,
            text="🔍",
            text_color=T_NEGRO,
            font=("poppins", 15, "normal"),
        )
        self.lbl_buscar.grid(row=0, column=1, padx=(0, 15), pady=4)

        # Boton Filtro
        self.btn_filtro = ctk.CTkButton(
            self.acciones_frame,
            text="☰",
            width=42,
            height=42,
            corner_radius=1,
            fg_color="#FFFFFF",
            hover_color="#F2F2F2",
            text_color="#111111",
            font=("poppins", 20, "normal"),
            command=self.toggle_menu_filtro,
        )
        self.btn_filtro.grid(row=0, column=1, padx=(0, 15), pady=5)
        self.menu_filtro=None


        self.btn_añadir = ctk.CTkButton(
            self.acciones_frame,
            text="Añadir Expediente",
            width=185,
            height=42,
            corner_radius=21,
            fg_color="#95A330",
            hover_color="#6D8927",
            font=("poppins", 12, "bold"),
            command=lambda: self.controller.solicitar_agregar() if self.controller else None,
        )
        self.btn_añadir.grid(row=0, column=2, sticky="ew", padx=(0, 0), pady=5)

    def cerrar_menu_filtro(self):
        if self.menu_filtro and self.menu_filtro.winfo_exists():
            self.menu_filtro.destroy()
        self.menu_filtro = None

    def _seleccionar_orden(self, clave):
        self.controller.aplicar_orden(clave)
        self.cerrar_menu_filtro()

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
            ("Especie: A → Z", "esp_asc"),
            ("Especie: Z → A", "esp_desc"),
            ("Fecha Aplicación: Ascendente", "faplic_asc"),
            ("Fecha Aplicación: Descendente", "faplic_desc"),
            ("Fecha Próxima: Ascendente", "fprox_asc"),
            ("Fecha Próxima: Descendente", "fprox_desc"),
        ]

        for texto, clave in opciones:
            activo = getattr(self.controller, "orden_actual", None) == clave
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
                command=lambda c=clave: self.controller.aplicar_orden(c),
            )
            btn.pack(padx=8, pady=4)

        self.update_idletasks()
        y_debajo_barra = (
            self.acciones_frame.winfo_y() + self.acciones_frame.winfo_height() + 4
        )
        self.menu_filtro.place(relx=1.0, x=-235, y=y_debajo_barra, anchor="ne")
        self.menu_filtro.lift()



    def crear_tabla(self):
        self.tabla_expedientes = tk.Frame(
            self,
            bg=VERDE_BORDE_TABLA,
            bd=0,
            highlightthickness=2,
            highlightbackground=VERDE_BORDE_TABLA,
        )
        self.tabla_expedientes.pack(fill="both", expand=True, padx=45, pady=(0, 10))

        self.titulos_tabla = tk.Frame(
            self.tabla_expedientes,
            bg=VERDE_HEADER_TABLA,
            height=40,
        )
        self.titulos_tabla.pack(fill="x", pady=(0, 1))
        self.titulos_tabla.pack_propagate(False)

        self.pesos_columnas = [3, 5, 7, 7, 7, 6, 6, 6]
        encabezados = [
            "N°",
            "ID Hist.",
            "Animal",
            "Veterinario",
            "Medicamento",
            "F. Aplicación",
            "F. Próxima",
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
                font=("poppins", 13, "bold"),
                fg="#111111",
                bg=VERDE_HEADER_TABLA,
                anchor="w" if 0 < col_idx < 7 else "center",
            )
            lbl.grid(row=0, column=col_idx, sticky="ew", padx=8)

        self.cuerpo_tabla = tk.Frame(self.tabla_expedientes, bg=VERDE_BORDE_TABLA)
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
            for c in range(8):
                fila_frame.grid_columnconfigure(
                    c, weight=self.pesos_columnas[c], uniform="col"
                )
                fila_frame.grid_rowconfigure(0, weight=1)

                if c == 7:
                    acciones_celda = tk.Frame(fila_frame, bg=FONDO_BLANCO)
                    acciones_celda.grid(row=0, column=c, sticky="ew", padx=4)

                    contenedor_btns = tk.Frame(acciones_celda, bg=FONDO_BLANCO)
                    contenedor_btns.pack(anchor="center")

                    btn_ver = ctk.CTkButton(
                        contenedor_btns,
                        text="👁",
                        width=26,
                        height=18,
                        font=("poppins", 14, "normal"),
                        fg_color="transparent",
                        hover_color="#D9E6B5",
                        text_color=T_NEGRO,
                        corner_radius=8,
                        cursor="hand2",
                    )

                    btn_editar = ctk.CTkButton(
                        contenedor_btns,
                        text="✏",
                        width=26,
                        height=18,
                        font=("poppins", 14, "normal"),
                        fg_color="transparent",
                        hover_color="#6D8927",
                        text_color=T_NEGRO,
                        corner_radius=8,
                        cursor="hand2",
                    )

                    btn_eliminar = ctk.CTkButton(
                        contenedor_btns,
                        text="🗑",
                        width=26,
                        height=18,
                        font=("poppins", 14, "normal"),
                        fg_color="transparent",
                        hover_color=ROJO_PILDORA,
                        text_color=T_NEGRO,
                        corner_radius=8,
                        cursor="hand2",
                    )

                    celdas.append({
                        "frame": acciones_celda,
                        "ver": btn_ver,
                        "editar": btn_editar,
                        "eliminar": btn_eliminar,
                    })
                else:
                    lbl = tk.Label(
                        fila_frame,
                        text="",
                        font=("Poppins", 14),
                        fg="#111111",
                        bg=FONDO_BLANCO,
                        anchor="w" if c > 0 else "center",
                    )
                    lbl.grid(row=0, column=c, sticky="ew", padx=8)
                    celdas.append(lbl)

            self.filas_widgets.append(celdas)

        self.paginacion_frame = ctk.CTkFrame(self, fg_color="transparent", height=40)
        self.paginacion_frame.pack(pady=(5, 10))

    def _on_buscar(self, _event):
        if self.controller:
            self.controller.buscar_expedientes(self.entry_buscar.get())

    def cargar_datos_tabla(self, busqueda=""):
        registros = self.controller.obtener_registros(busqueda) if self.controller else []
        self.renderizar_registros(registros)

    def renderizar_registros(self, registros):
        self.registros_filtrados = list(registros) if registros else []
        self.pagina_actual = 0
        self.renderizar_filas()

    def cambiar_pagina(self, idx):
        self.pagina_actual = idx
        self.renderizar_filas()

    def renderizar_filas(self, filas=None, filas_por_pagina=None):
        datos = filas if filas is not None else self.registros_filtrados
        por_pagina = filas_por_pagina if filas_por_pagina is not None else self.filas_por_pagina

        total_paginas = max(1, math.ceil(len(datos) / por_pagina))
        if self.pagina_actual > total_paginas - 1:
            self.pagina_actual = max(0, total_paginas - 1)

        inicio = self.pagina_actual * por_pagina
        fin = inicio + por_pagina
        pagina_datos = datos[inicio:fin]

        for idx_fila in range(por_pagina):
            celdas = self.filas_widgets[idx_fila]
            acciones = celdas[7]

            if idx_fila < len(pagina_datos):
                reg = pagina_datos[idx_fila]
                num_global = inicio + idx_fila + 1
                id_hist = reg[0]
                cod_animal = reg[1] or ""
                especie = reg[2] or ""
                vet = reg[3] or ""
                med = reg[4] or ""
                f_apli = reg[5] or ""
                f_prox = reg[6] or ""

                animal_texto = (
                    f"{cod_animal} - {especie}"
                    if cod_animal and especie
                    else (cod_animal or especie)
                )

                valores = [
                    str(num_global),
                    str(id_hist),
                    str(animal_texto),
                    str(vet),
                    str(med),
                    str(f_apli),
                    str(f_prox),
                ]
                for c_idx, valor in enumerate(valores):
                    celdas[c_idx].configure(text=valor, font=("Poppins", 14))

                acciones["ver"].pack(side="left", padx=1)
                acciones["editar"].pack(side="left", padx=1)
                acciones["eliminar"].pack(side="left", padx=1)

                acciones["ver"].configure(
                    command=lambda r=reg: self.controller.solicitar_detalle(r) if self.controller else None
                )
                acciones["editar"].configure(
                    command=lambda r=reg: self.controller.solicitar_editar(r) if self.controller else None
                )
                acciones["eliminar"].configure(
                    command=lambda id_h=id_hist: self.controller.solicitar_borrar(id_h) if self.controller else None
                )
            else:
                for c_idx in range(7):
                    celdas[c_idx].configure(text="", font=("Poppins", 14))

                acciones["ver"].pack_forget()
                acciones["editar"].pack_forget()
                acciones["eliminar"].pack_forget()

    def construir_paginacion(self,total_registros=None, pagina_actual=None):
        for widget in self.paginacion_frame.winfo_children():
            widget.destroy()

        if pagina_actual is not None:
            self.pagina_actual = pagina_actual

        total_items = (
            total_registros
            if total_registros is not None
            else len(self.registros_filtrados)
        )

        total_paginas = max(1, math.ceil(total_items / self.filas_por_pagina))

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
        paginas_a_mostrar = set()
        paginas_a_mostrar.add(0)
        paginas_a_mostrar.add(total_paginas - 1)

        for i in range(
            max(0, self.pagina_actual - rango_visible),
            min(total_paginas, self.pagina_actual + rango_visible + 1),
        ):
            paginas_a_mostrar.add(i)

        paginas_ordenadas = sorted(list(paginas_a_mostrar))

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
                fg_color=VERDE_OLIVA if es_actual else "#757575",
                hover_color=VERDE_OLIVA,
                command=lambda idx=p: self.cambiar_pagina(idx),
                **ESTILO_BTN,
            )
            btn_p.pack(side="left", padx=2)
            ultimo_idx = p

        btn_siguiente = ctk.CTkButton(
            self.paginacion_frame,
            text=">",
            fg_color="#757575" if self.pagina_actual < total_paginas - 1 else "#D3D3D3",
            hover_color=VERDE_OLIVA if self.pagina_actual < total_paginas - 1 else "#D3D3D3",
            state="normal" if self.pagina_actual < total_paginas - 1 else "disabled",
            command=lambda: self.cambiar_pagina(self.pagina_actual + 1),
            **ESTILO_BTN,
        )
        btn_siguiente.pack(side="left", padx=2)

    def _crear_modal_base(self, titulo, ancho, alto):
        raiz = self.winfo_toplevel()
        top = ctk.CTkToplevel(raiz)
        top.title(titulo)
        top.minsize(ancho, alto)
        top.maxsize(ancho, alto)
        top.resizable(False, False)
        top.configure(fg_color=FONDO_CREMA_MODAL)

        raiz.update_idletasks()
        x = max(0, int(raiz.winfo_rootx() + (raiz.winfo_width() // 2) - (ancho // 2)))
        y = max(0, int(raiz.winfo_rooty() + (raiz.winfo_height() // 2) - (alto // 2)))
        top.geometry(f"{ancho}x{alto}+{x}+{y}")
        top.after(50, lambda: top.geometry(f"{ancho}x{alto}+{x}+{y}"))

        top.lift()
        top.focus_force()
        top.grab_set()
        return top

    def abrir_ventana_detalle(self, detalle: dict):
        def con_nombre(identificador, nombre):
            return f"{identificador} - {nombre}" if nombre else str(identificador)

        top = self._crear_modal_base("Detalle del Expediente", 580, 540)

        frameCabeza = ctk.CTkFrame(top, fg_color="transparent")
        frameCabeza.pack(fill="x", padx=14, pady=(12, 6))
        frameCabeza.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frameCabeza,
            text="Información",
            font=EN_EMERGENTE,
            text_color=T_NEGRO,
        ).grid(row=0, column=0, pady=(2, 0))

        ctk.CTkLabel(
            frameCabeza,
            text=f"Detalle del expediente #{detalle['id_historial']}",
            font=("poppins", 15, "normal"),
            text_color=T_NEGRO,
        ).grid(row=1, column=0, pady=(0, 4))

        frameInfo = ctk.CTkScrollableFrame(
            top,
            fg_color="#FFFFFF",
            corner_radius=12,
            border_width=2,
            border_color=VERDE_BORDE_TABLA,
        )
        frameInfo.pack(fill="both", expand=True, padx=18, pady=(4, 8))
        frameInfo.grid_columnconfigure(1, weight=1)

        campos_detalle = [
            ("ID Historial:", detalle.get("id_historial")),
            ("Animal:", con_nombre(detalle.get("animal", ""), detalle.get("especie", ""))),
            ("Veterinario:", con_nombre(detalle.get("veterinario", ""), detalle.get("nombre_vet", ""))),
            ("Medicamento:", con_nombre(detalle.get("medicamento", ""), detalle.get("nombre_med", ""))),
            ("Fecha de Aplicación:", detalle.get("fechaAplicacion")),
            ("Fecha Próxima:", detalle.get("fechaProxima")),
            ("Tipo de Evento:", detalle.get("tipo_evento")),
            ("Peso Actual:", f"{detalle.get('peso_actual')} kg" if detalle.get("peso_actual") not in (None, "") else ""),
        ]

        for fila_idx, (etiqueta, valor) in enumerate(campos_detalle):
            ctk.CTkLabel(
                frameInfo,
                text=etiqueta,
                font=("poppins", 13, "bold"),
                text_color=T_NEGRO,
                anchor="e",
            ).grid(row=fila_idx, column=0, padx=(10, 8), pady=5, sticky="ne")

            entry_val = ctk.CTkEntry(
                frameInfo,
                font=("poppins", 13, "normal"),
                fg_color="#FFFFFF",
                text_color=T_NEGRO,
                height=30,
            )
            entry_val.insert(0, str(valor) if valor is not None else "")
            entry_val.configure(state="disabled")
            entry_val.grid(row=fila_idx, column=1, padx=(4, 12), pady=5, sticky="ew")

        fila_diag = len(campos_detalle)
        ctk.CTkLabel(
            frameInfo,
            text="Diagnóstico / Motivo:",
            font=("poppins", 13, "bold"),
            text_color=T_NEGRO,
            anchor="ne",
        ).grid(row=fila_diag, column=0, padx=(10, 8), pady=(6, 4), sticky="ne")

        txt_diag = ctk.CTkTextbox(
            frameInfo,
            corner_radius=10,
            border_width=2,
            border_color=VERDE_BORDE_TABLA,
            height=90,
            font=("poppins", 13, "normal"),
            fg_color="#FFFFFF",
            text_color=T_NEGRO,
        )
        diag_texto = detalle.get("diagnostico_motivo") or "Sin diagnóstico / motivo"
        txt_diag.insert("1.0", str(diag_texto))
        txt_diag.configure(state="disabled")
        txt_diag.grid(row=fila_diag, column=1, padx=(4, 12), pady=(6, 8), sticky="ew")

        frameBotones = ctk.CTkFrame(top, fg_color="transparent")
        frameBotones.pack(fill="x", padx=14, pady=(4, 12))
        frameBotones.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(
            frameBotones,
            text="Cerrar",
            font=T_CUERPO,
            text_color=T_NEGRO,
            fg_color=VERDE_LIMA_BTN,
            corner_radius=20,
            command=top.destroy,
        ).grid(row=0, column=0, pady=(2, 0))

    def abrir_ventana_formulario(self, titulo, registro=None, on_submit=None):
        """
        `registro` puede ser un dict (proveniente de obtener_detalle al editar)
        o una tupla de 10 elementos de Expedientes.mostrar().
        """
        top = self._crear_modal_base(titulo, 740, 610)

        lbl_title = ctk.CTkLabel(
            top,
            text=titulo,
            font=EN_EMERGENTE,
            text_color=T_NEGRO,
        )
        lbl_title.pack(pady=(16, 10))

        def obtener_valor(clave_dict, idx_tupla):
            if isinstance(registro, dict):
                val = registro.get(clave_dict)
                return "" if val is None else str(val)
            if isinstance(registro, (list, tuple)) and len(registro) > idx_tupla:
                val = registro[idx_tupla]
                return "" if val is None else str(val)
            return ""

        campos_izq = [
            ("ID Historial (Numérico):", obtener_valor("id_historial", 0)),
            ("Animal (ID código):", obtener_valor("animal", 1)),
            ("Veterinario (Núm. Empleado):", obtener_valor("veterinario", 3)),
            ("Medicamento (ID):", obtener_valor("medicamento", 4)),
        ]

        campos_der = [
            ("Fecha Aplicación (AAAA-MM-DD):", obtener_valor("fechaAplicacion", 5)),
            ("Fecha Próxima (AAAA-MM-DD):", obtener_valor("fechaProxima", 6)),
            ("Tipo de Evento:", obtener_valor("tipo_evento", 7)),
            ("Peso Actual (kg):", obtener_valor("peso_actual", 8)),
        ]

        diag_default = obtener_valor("diagnostico_motivo", 9)

        contenedor = ctk.CTkFrame(top, fg_color="transparent")
        contenedor.pack(fill="x", padx=36)
        contenedor.grid_columnconfigure((0, 1), weight=1, uniform="columnas")

        col_izq = ctk.CTkFrame(contenedor, fg_color="transparent")
        col_izq.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

        col_der = ctk.CTkFrame(contenedor, fg_color="transparent")
        col_der.grid(row=0, column=1, sticky="nsew", padx=(15, 0))

        entries = {}
        lbl_especie = None
        for columna, campos in ((col_izq, campos_izq), (col_der, campos_der)):
            for label_text, default_val in campos:
                lbl = ctk.CTkLabel(
                    columna,
                    text=label_text,
                    font=("poppins", 12, "bold"),
                    text_color=T_NEGRO,
                )
                lbl.pack(anchor="w")
                entry = ctk.CTkEntry(
                    columna,
                    font=("poppins", 13),
                    height=34,
                    fg_color=FONDO_BLANCO,
                    text_color=T_NEGRO,
                )
                entry.pack(fill="x", pady=(2, 10))
                if default_val:
                    entry.insert(0, default_val)

                if titulo == "Editar Expediente" and label_text.startswith("ID Historial"):
                    entry.configure(state="disabled")

                if label_text.startswith("Fecha"):
                    entry.bind("<KeyRelease>", lambda e, en=entry: self._formatear_fecha(en, e))

                entries[label_text] = entry
                if label_text == "Animal (ID código):":
                    lbl_especie = ctk.CTkLabel(
                        columna,
                        text="Especie: —",
                        font=("poppins", 11, "normal"),
                        text_color="#4A3B2C",
                    )
                    lbl_especie.pack(anchor="w", pady=(0, 3))
        def actualizar_especie(_event=None):
            if not lbl_especie:
                return
            cod = entries["Animal (ID código):"].get().strip()
            if not cod:
                lbl_especie.configure(text="Especie: —", text_color="#4A3B2C")
                return

            especie_encontrada = None
            if self.controller and hasattr(self.controller, "obtener_especie_por_animal"):
                especie_encontrada = self.controller.obtener_especie_por_animal(cod)
            else:
                try:
                    from models.model_expediente import Expedientes
                    especie_encontrada = Expedientes.obtener_especie_por_codigo(cod)
                except Exception:
                    especie_encontrada = None

            if especie_encontrada:
                lbl_especie.configure(text=f"Especie: {especie_encontrada}", text_color="#2E5A1C")
            else:
                lbl_especie.configure(text="Especie: No encontrada", text_color=ROJO_OSCURO)
        if "Animal (ID código):" in entries:
            entries["Animal (ID código):"].bind("<KeyRelease>", actualizar_especie)
            entries["Animal (ID código):"].bind("<FocusOut>", actualizar_especie)
            actualizar_especie()

        lbl_diag = ctk.CTkLabel(
            top,
            text="Diagnóstico / Motivo:",
            font=("poppins", 12, "bold"),
            text_color=T_NEGRO,
        )
        lbl_diag.pack(anchor="w", padx=36)

        txt_diag = ctk.CTkTextbox(
            top,
            font=("poppins", 13),
            height=120,
            wrap="word",
            fg_color=FONDO_BLANCO,
            text_color=T_NEGRO,
            border_width=2,
            border_color=VERDE_BORDE_TABLA,
        )
        if diag_default:
            txt_diag.insert("1.0", diag_default)

        def recolectar_y_enviar():
            if not on_submit:
                return
            datos_form = {
                "id_historial": entries["ID Historial (Numérico):"].get().strip(),
                "animal": entries["Animal (ID código):"].get().strip(),
                "veterinario": entries["Veterinario (Núm. Empleado):"].get().strip(),
                "medicamento": entries["Medicamento (ID):"].get().strip(),
                "fechaAplicacion": entries["Fecha Aplicación (AAAA-MM-DD):"].get().strip(),
                "fechaProxima": entries["Fecha Próxima (AAAA-MM-DD):"].get().strip(),
                "tipo_evento": entries["Tipo de Evento:"].get().strip(),
                "peso_actual": entries["Peso Actual (kg):"].get().strip(),
                "diagnostico_motivo": txt_diag.get("1.0", "end").strip(),
            }
            on_submit(datos_form, top)

        frame_botones = ctk.CTkFrame(top, fg_color="transparent")
        frame_botones.pack(side="bottom", pady=(6, 18))

        btn_guardar = ctk.CTkButton(
            frame_botones,
            text="Guardar",
            font=T_CUERPO,
            fg_color=VERDE_LIMA_HOVER,
            hover_color=VERDE_OLIVA,
            text_color=T_NEGRO,
            corner_radius=20,
            width=150,
            height=38,
            command=recolectar_y_enviar,
        )
        btn_guardar.pack(side="left", padx=10)

        btn_cancelar = ctk.CTkButton(
            frame_botones,
            text="Cancelar",
            font=T_CUERPO,
            fg_color="transparent",
            border_width=2,
            border_color=ROJO_OSCURO,
            text_color=T_NEGRO,
            corner_radius=20,
            width=150,
            height=38,
            command=top.destroy,
        )
        btn_cancelar.pack(side="left", padx=10)

        txt_diag.pack(fill="both", expand=True, padx=36, pady=(2, 8))

    @staticmethod
    def _formatear_fecha(entry, event=None):
        texto = entry.get()
        pos = entry.index("insert")
        digitos_antes = sum(c.isdigit() for c in texto[:pos])
        digitos = "".join(c for c in texto if c.isdigit())[:8]

        formato = digitos[:4]
        if len(digitos) > 4:
            formato += "-" + digitos[4:6]
        if len(digitos) > 6:
            formato += "-" + digitos[6:8]

        if event is not None and event.char.isdigit() and len(digitos) in (4, 6):
            formato += "-"

        if formato == texto:
            return

        entry.delete(0, "end")
        entry.insert(0, formato)

        if digitos_antes >= len(digitos):
            nueva_pos = len(formato)
        else:
            nueva_pos, contados = 0, 0
            while nueva_pos < len(formato) and contados < digitos_antes:
                if formato[nueva_pos].isdigit():
                    contados += 1
                nueva_pos += 1
        entry.icursor(nueva_pos)