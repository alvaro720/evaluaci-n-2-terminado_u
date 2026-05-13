import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import time

from openpyxl            import Workbook
from openpyxl.styles     import Font, PatternFill, Alignment
from openpyxl.utils      import get_column_letter

from Dao.DAOAdministrador import DAOAdministrador
from Dao.DAODepartamento  import DAODepartamento
from Dao.DAOEmpleado      import DAOEmpleado
from Dao.DAOProyecto      import DAOProyecto
from Dao.DAORegistro      import DAORegistro

from clases.Administrador import Administrador
from clases.Departamento  import Departamento
from clases.Empleado      import Empleado
from clases.Proyecto      import Proyecto
from clases.Registro      import Registro

from Seguridad import Seguridad


# ─────────────────────────────────────────────────────────────────────────────
#  PALETA DE COLORES  (idéntica a la plantilla)
# ─────────────────────────────────────────────────────────────────────────────
FONDO  = "#f4f6fb"
MENU   = "#0f172a"
AZUL   = "#2563eb"
BLANCO = "#ffffff"
TEXTO  = "#1e293b"
GRIS   = "#94a3b8"
VERDE  = "#22c55e"
ROJO   = "#ef4444"
AMARILLO = "#f59e0b"

# ─────────────────────────────────────────────────────────────────────────────
#  PARÁMETROS DE SEGURIDAD
# ─────────────────────────────────────────────────────────────────────────────
MAX_INTENTOS     = 3      # intentos fallidos antes de bloqueo
BLOQUEO_SEGUNDOS = 30     # segundos de bloqueo tras agotar intentos


# ═════════════════════════════════════════════════════════════════════════════
#  CLASE PRINCIPAL
# ═════════════════════════════════════════════════════════════════════════════
class App:

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Sistema de Gestión Empresarial")
        self.root.geometry("1300x720")
        self.root.minsize(1100, 620)
        self.root.configure(bg=FONDO)

        # ── Seguridad de autenticación ─────────────────────────────────────
        self.intentos_fallidos = 0
        self.bloqueado_hasta   = None   # timestamp float (time.time())

        # ── Estado de sesión ───────────────────────────────────────────────
        self.usuario_actual = None
        self.rol_actual     = None

        # ── Layout fijo: sidebar izquierdo + área de contenido ─────────────
        self.sidebar = tk.Frame(self.root, bg=MENU, width=230)
        self.sidebar.place(x=0, y=0, relheight=1)
        self.sidebar.pack_propagate(False)

        self.contenido = tk.Frame(self.root, bg=FONDO)
        self.contenido.place(x=230, y=0, relheight=1, relwidth=1, width=-230)

        self.mostrar_login()

    # ─────────────────────────────────────────────────────────────────────────
    #  UTILIDADES GENERALES
    # ─────────────────────────────────────────────────────────────────────────

    def _limpiar_contenido(self):
        for w in self.contenido.winfo_children():
            w.destroy()

    def _limpiar_sidebar(self):
        for w in self.sidebar.winfo_children():
            w.destroy()

    def _boton_menu(self, texto: str, comando):
        """Botón estándar para la barra lateral."""
        tk.Button(
            self.sidebar,
            text=texto,
            command=comando,
            bg=MENU, fg="white",
            activebackground=AZUL, activeforeground="white",
            relief="flat", font=("Arial", 11),
            anchor="w", padx=22, height=2,
            cursor="hand2", bd=0
        ).pack(fill="x", pady=1)

    def _titulo_seccion(self, texto: str):
        tk.Label(
            self.contenido, text=texto,
            bg=FONDO, fg=TEXTO, font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=30, pady=(22, 4))
        tk.Frame(self.contenido, bg="#e2e8f0", height=1).pack(
            fill="x", padx=30, pady=(0, 6))

    # ─────────────────────────────────────────────────────────────────────────
    #  PANTALLA DE LOGIN — CON MEDIDAS DE SEGURIDAD
    # ─────────────────────────────────────────────────────────────────────────

    def mostrar_login(self):

        self._limpiar_contenido()
        self._limpiar_sidebar()
        self.usuario_actual = None
        self.rol_actual     = None

        # Marco centrado
        frame = tk.Frame(self.contenido, bg=FONDO)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        # Encabezado
        tk.Label(frame, text="SGE", bg=FONDO, fg=AZUL,
                 font=("Arial", 44, "bold")).pack()
        tk.Label(frame, text="Sistema de Gestión Empresarial",
                 bg=FONDO, fg=GRIS, font=("Arial", 12)).pack()
        tk.Frame(frame, bg="#e2e8f0", height=1, width=400).pack(pady=18)
        tk.Label(frame, text="Inicio de Sesión", bg=FONDO, fg=TEXTO,
                 font=("Arial", 20, "bold")).pack(pady=(0, 18))

        # Campo RUT
        tk.Label(frame, text="RUT", bg=FONDO, fg=TEXTO,
                 font=("Arial", 11, "bold")).pack(anchor="w")
        entry_rut = tk.Entry(frame, width=40, font=("Arial", 11),
                             relief="solid", bd=1)
        entry_rut.pack(pady=(4, 14), ipady=6)

        # Campo Contraseña con toggle visibilidad
        tk.Label(frame, text="Contraseña", bg=FONDO, fg=TEXTO,
                 font=("Arial", 11, "bold")).pack(anchor="w")

        pw_frame = tk.Frame(frame, bg=FONDO)
        pw_frame.pack(pady=(4, 14), anchor="w")

        entry_pw = tk.Entry(pw_frame, width=33, font=("Arial", 11),
                            show="*", relief="solid", bd=1)
        entry_pw.pack(side="left", ipady=6)

        visible = tk.BooleanVar(value=False)

        def _toggle_pw():
            visible.set(not visible.get())
            entry_pw.config(show="" if visible.get() else "*")
            btn_ojo.config(text="🙈" if visible.get() else "👁")

        btn_ojo = tk.Button(pw_frame, text="👁", bg=FONDO, relief="flat",
                            cursor="hand2", font=("Arial", 14),
                            command=_toggle_pw, bd=0)
        btn_ojo.pack(side="left", padx=5)

        # Etiqueta de estado (errores / bloqueo / intentos)
        lbl_estado = tk.Label(frame, text="", bg=FONDO,
                              font=("Arial", 10), wraplength=390)
        lbl_estado.pack(pady=(0, 10))

        # Botón principal de ingreso
        btn_ingresar = tk.Button(
            frame,
            text="Iniciar Sesión",
            bg=AZUL, fg="white",
            relief="flat", bd=0,
            font=("Arial", 12, "bold"),
            width=32, height=2,
            cursor="hand2",
            command=lambda: self._procesar_login(
                entry_rut.get().strip(), entry_pw.get(),
                lbl_estado, btn_ingresar
            )
        )
        btn_ingresar.pack(pady=6)

        # Enter ejecuta el mismo flujo validado
        self.root.bind(
            "<Return>",
            lambda e: self._procesar_login(
                entry_rut.get().strip(), entry_pw.get(),
                lbl_estado, btn_ingresar
            )
        )

        entry_rut.focus_set()

        # Restaurar bloqueo si venimos de una sesión con bloqueo activo
        if self._esta_bloqueado():
            btn_ingresar.config(state="disabled")
            self._tick_bloqueo(lbl_estado, btn_ingresar)

    # ── Lógica de autenticación ──────────────────────────────────────────────

    def _esta_bloqueado(self) -> bool:
        return self.bloqueado_hasta is not None and \
               (self.bloqueado_hasta - time.time()) > 0

    def _segundos_restantes(self) -> int:
        if self.bloqueado_hasta is None:
            return 0
        return max(0, int(self.bloqueado_hasta - time.time()))

    def _tick_bloqueo(self, lbl, btn):
        """Cuenta regresiva que se actualiza cada segundo."""
        seg = self._segundos_restantes()
        if seg > 0:
            lbl.config(
                text=f"⛔  Acceso bloqueado. Espere {seg} segundo(s).",
                fg=ROJO)
            self.root.after(1000, lambda: self._tick_bloqueo(lbl, btn))
        else:
            lbl.config(text="✔  Puede intentar nuevamente.", fg=VERDE)
            btn.config(state="normal")

    def _procesar_login(self, rut: str, clave: str, lbl_estado, btn_ingresar):
        # 1. Verificar bloqueo activo
        if self._esta_bloqueado():
            lbl_estado.config(
                text=f"⛔  Cuenta bloqueada. "
                     f"Espere {self._segundos_restantes()}s.", fg=ROJO)
            return

        # 2. Validar campos vacíos (nunca consultar BD con datos vacíos)
        if not rut:
            lbl_estado.config(text="⚠  Ingrese su RUT.", fg=AMARILLO)
            return
        if not clave:
            lbl_estado.config(text="⚠  Ingrese su contraseña.", fg=AMARILLO)
            return

        # 3. Intentar autenticación contra la BD
        try:
            # ── Buscar en Administradores ──────────────────────────────────
            usuario = DAOAdministrador().buscar(rut)
            if usuario is not None:
                valida = self._verificar_clave(clave, usuario.get_contrasena())
                if valida:
                    self._login_exitoso(usuario, "Administrador", btn_ingresar)
                    return

            # ── Buscar en Empleados ────────────────────────────────────────
            usuario = DAOEmpleado().buscar(rut)
            if usuario is not None:
                valida = self._verificar_clave(clave, usuario.get_contrasena())
                if valida:
                    self._login_exitoso(usuario, "Empleado", btn_ingresar)
                    return

            # 4. Credenciales incorrectas → registrar intento fallido
            self.intentos_fallidos += 1
            restantes = MAX_INTENTOS - self.intentos_fallidos

            if self.intentos_fallidos >= MAX_INTENTOS:
                self.bloqueado_hasta   = time.time() + BLOQUEO_SEGUNDOS
                self.intentos_fallidos = 0
                btn_ingresar.config(state="disabled")
                self._tick_bloqueo(lbl_estado, btn_ingresar)
            else:
                lbl_estado.config(
                    text=f"✘  RUT o contraseña incorrectos. "
                         f"Intentos restantes: {restantes}",
                    fg=ROJO)

        except Exception as ex:
            lbl_estado.config(text=f"✘  Error de conexión: {ex}", fg=ROJO)

    @staticmethod
    def _verificar_clave(clave_plana: str, clave_almacenada: str) -> bool:
        try:
            return Seguridad.validar_clave(clave_plana, clave_almacenada)
        except Exception:
            return clave_plana == clave_almacenada

    def _login_exitoso(self, usuario, rol: str, btn_ingresar):
        self.intentos_fallidos = 0
        self.bloqueado_hasta   = None
        self.usuario_actual    = usuario
        self.rol_actual        = rol
        self.root.unbind("<Return>")

        if rol == "Administrador":
            self._panel_admin()
        else:
            self._panel_empleado()

    # ─────────────────────────────────────────────────────────────────────────
    #  PANEL ADMINISTRADOR
    # ─────────────────────────────────────────────────────────────────────────

    def _panel_admin(self):
        self._limpiar_sidebar()

        tk.Label(self.sidebar, text="SGE", bg=MENU, fg="white",
                 font=("Arial", 28, "bold")).pack(pady=(28, 2))
        nombre_corto = self.usuario_actual.get_nombre()[:20]
        tk.Label(self.sidebar, text=nombre_corto,
                 bg=MENU, fg=GRIS, font=("Arial", 9)).pack()
        tk.Label(self.sidebar, text="Administrador",
                 bg=MENU, fg=AZUL, font=("Arial", 9, "bold")).pack(pady=(0, 10))
        tk.Frame(self.sidebar, bg="#1e293b", height=1).pack(
            fill="x", padx=18, pady=5)

        self._boton_menu("👤   Administradores", self._vista_administradores)
        self._boton_menu("👥   Empleados",        self._vista_empleados)
        self._boton_menu("🏢   Departamentos",    self._vista_departamentos)
        self._boton_menu("📋   Proyectos",        self._vista_proyectos)
        self._boton_menu("📝   Registros",        self._vista_registros)
        self._boton_menu("📊   Exportar Excel",   self._vista_exportar)

        tk.Frame(self.sidebar, bg="#1e293b", height=1).pack(
            fill="x", padx=18, pady=10)
        self._boton_menu("🚪   Cerrar Sesión", self.mostrar_login)

        self._vista_administradores()   # vista inicial al ingresar

    # ─────────────────────────────────────────────────────────────────────────
    #  PANEL EMPLEADO
    # ─────────────────────────────────────────────────────────────────────────

    def _panel_empleado(self):
        self._limpiar_sidebar()

        tk.Label(self.sidebar, text="SGE", bg=MENU, fg="white",
                 font=("Arial", 28, "bold")).pack(pady=(28, 2))
        nombre_corto = self.usuario_actual.get_nombre()[:20]
        tk.Label(self.sidebar, text=nombre_corto,
                 bg=MENU, fg=GRIS, font=("Arial", 9)).pack()
        tk.Label(self.sidebar, text="Empleado",
                 bg=MENU, fg=VERDE, font=("Arial", 9, "bold")).pack(pady=(0, 10))
        tk.Frame(self.sidebar, bg="#1e293b", height=1).pack(
            fill="x", padx=18, pady=5)

        self._boton_menu("📝   Registros", self._vista_registros)

        tk.Frame(self.sidebar, bg="#1e293b", height=1).pack(
            fill="x", padx=18, pady=10)
        self._boton_menu("🚪   Cerrar Sesión", self.mostrar_login)

        self._vista_registros()

    # ─────────────────────────────────────────────────────────────────────────
    #  COMPONENTE: TREEVIEW (tabla de datos)
    # ─────────────────────────────────────────────────────────────────────────

    def _crear_treeview(self, columnas: tuple) -> ttk.Treeview:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Tabla.Treeview",
                        background=BLANCO, fieldbackground=BLANCO,
                        foreground=TEXTO, rowheight=34,
                        font=("Arial", 10))
        style.configure("Tabla.Treeview.Heading",
                        background="#e2e8f0", foreground=TEXTO,
                        font=("Arial", 10, "bold"), relief="flat")
        style.map("Tabla.Treeview",
                  background=[("selected", AZUL)],
                  foreground=[("selected", "white")])

        contenedor = tk.Frame(self.contenido, bg=BLANCO)
        contenedor.pack(fill="both", expand=True, padx=30, pady=(6, 14))

        scroll_y = ttk.Scrollbar(contenedor, orient="vertical")
        scroll_y.pack(side="right", fill="y")
        scroll_x = ttk.Scrollbar(contenedor, orient="horizontal")
        scroll_x.pack(side="bottom", fill="x")

        tree = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            style="Tabla.Treeview",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        for col in columnas:
            tree.heading(col, text=col)
            tree.column(col, width=140, minwidth=80)

        scroll_y.config(command=tree.yview)
        scroll_x.config(command=tree.xview)
        tree.pack(fill="both", expand=True)
        return tree

    # ─────────────────────────────────────────────────────────────────────────
    #  COMPONENTE: BARRA DE ACCIONES (búsqueda + botón registrar)
    # ─────────────────────────────────────────────────────────────────────────

    def _barra_acciones(self, on_buscar=None, on_registrar=None,
                        hint: str = "Buscar..."):
        barra = tk.Frame(self.contenido, bg=FONDO)
        barra.pack(fill="x", padx=30, pady=(4, 2))

        entry = tk.Entry(barra, width=36, font=("Arial", 10),
                         relief="solid", bd=1, fg=GRIS)
        entry.insert(0, hint)

        def _focus_in(e):
            if entry.get() == hint:
                entry.delete(0, "end")
                entry.config(fg=TEXTO)

        def _focus_out(e):
            if not entry.get():
                entry.insert(0, hint)
                entry.config(fg=GRIS)

        entry.bind("<FocusIn>",  _focus_in)
        entry.bind("<FocusOut>", _focus_out)
        entry.pack(side="left", ipady=5, padx=(0, 8))

        if on_buscar:
            tk.Button(
                barra, text="Buscar", bg=AZUL, fg="white",
                relief="flat", bd=0, cursor="hand2",
                font=("Arial", 10), padx=12, pady=5,
                command=lambda: on_buscar(
                    "" if entry.get() == hint else entry.get())
            ).pack(side="left")

        if on_registrar:
            tk.Button(
                barra, text="＋  Registrar", bg=VERDE, fg="white",
                relief="flat", bd=0, cursor="hand2",
                font=("Arial", 10, "bold"), padx=14, pady=5,
                command=on_registrar
            ).pack(side="right")

        return entry

    # ─────────────────────────────────────────────────────────────────────────
    #  COMPONENTE: BOTONES DE FILA (editar / eliminar sobre selección)
    # ─────────────────────────────────────────────────────────────────────────

    def _botones_tabla(self, on_editar, on_eliminar):
        f = tk.Frame(self.contenido, bg=FONDO)
        f.pack(fill="x", padx=30, pady=(4, 0))
        tk.Button(f, text="✏  Editar",   bg=AZUL, fg="white",
                  relief="flat", bd=0, cursor="hand2",
                  font=("Arial", 10), padx=12, pady=5,
                  command=on_editar).pack(side="left", padx=(0, 8))
        tk.Button(f, text="🗑  Eliminar", bg=ROJO, fg="white",
                  relief="flat", bd=0, cursor="hand2",
                  font=("Arial", 10), padx=12, pady=5,
                  command=on_eliminar).pack(side="left")

    # ─────────────────────────────────────────────────────────────────────────
    #  COMPONENTE: FORMULARIO MODAL (registro / edición)
    # ─────────────────────────────────────────────────────────────────────────

    def _abrir_formulario(self, titulo_form: str, campos: list,
                          on_guardar, datos_iniciales: dict = None,
                          campos_especiales: dict = None):

        if campos_especiales is None:
            campos_especiales = {}
        if datos_iniciales is None:
            datos_iniciales = {}

        win = tk.Toplevel(self.root)
        win.title(titulo_form)
        win.configure(bg=BLANCO)
        win.grab_set()
        win.resizable(False, False)

        alto = min(160 + len(campos) * 72, 680)
        win.geometry(f"500x{alto}")
        win.update_idletasks()
        # Centrar respecto a la ventana principal
        rx = self.root.winfo_x() + (self.root.winfo_width()  - 500) // 2
        ry = self.root.winfo_y() + (self.root.winfo_height() - alto) // 2
        win.geometry(f"500x{alto}+{rx}+{ry}")

        tk.Label(win, text=titulo_form, bg=BLANCO, fg=TEXTO,
                 font=("Arial", 16, "bold")).pack(anchor="w", padx=25, pady=(18, 4))
        tk.Frame(win, bg="#e2e8f0", height=1).pack(fill="x", padx=25, pady=(0, 6))

        # Canvas scrollable para formularios largos
        canvas = tk.Canvas(win, bg=BLANCO, highlightthickness=0)
        scrollbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        sf = tk.Frame(canvas, bg=BLANCO)
        sf.bind("<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=sf, anchor="nw", width=470)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True, padx=(10, 0))

        entries = {}

        for campo in campos:
            tipo = campos_especiales.get(campo, "texto")
            tk.Label(sf, text=campo, bg=BLANCO, fg=TEXTO,
                     font=("Arial", 10, "bold")).pack(
                anchor="w", padx=22, pady=(12, 3))

            if tipo == "password":
                pf = tk.Frame(sf, bg=BLANCO)
                pf.pack(anchor="w", padx=22)
                e = tk.Entry(pf, width=34, font=("Arial", 10),
                             show="*", relief="solid", bd=1)
                e.pack(side="left", ipady=5)
                vis = tk.BooleanVar(value=False)
                ref = [None]

                def _mk_toggle(entry, var, ref_):
                    def _t():
                        var.set(not var.get())
                        entry.config(show="" if var.get() else "*")
                        ref_[0].config(text="🙈" if var.get() else "👁")
                    return _t

                btn_ = tk.Button(pf, text="👁", bg=BLANCO, relief="flat",
                                 cursor="hand2", font=("Arial", 13), bd=0)
                ref[0] = btn_
                btn_.config(command=_mk_toggle(e, vis, ref))
                btn_.pack(side="left", padx=4)
                entries[campo] = e

            elif tipo.startswith("dropdown:"):
                opciones = tipo.split(":", 1)[1].split(",")
                ini = datos_iniciales.get(campo, opciones[0])
                # Verificar que el valor inicial existe en las opciones
                if ini not in opciones:
                    ini = opciones[0]
                var = tk.StringVar(value=ini)
                cb = ttk.Combobox(sf, textvariable=var, values=opciones,
                                  state="readonly", width=39,
                                  font=("Arial", 10))
                cb.pack(anchor="w", padx=22)
                entries[campo] = var

            elif tipo == "readonly":
                e = tk.Entry(sf, width=42, font=("Arial", 10),
                             relief="solid", bd=1,
                             state="normal",
                             readonlybackground="#f1f5f9",
                             disabledforeground=TEXTO)
                e.pack(anchor="w", padx=22, ipady=5)
                if campo in datos_iniciales:
                    e.insert(0, str(datos_iniciales[campo]))
                e.config(state="readonly")
                entries[campo] = e

            else:   # texto normal
                e = tk.Entry(sf, width=42, font=("Arial", 10),
                             relief="solid", bd=1)
                e.pack(anchor="w", padx=22, ipady=5)
                if campo in datos_iniciales:
                    e.insert(0, str(datos_iniciales[campo]))
                entries[campo] = e

        # Etiqueta de error
        lbl_err = tk.Label(sf, text="", bg=BLANCO, fg=ROJO,
                           font=("Arial", 9), wraplength=440)
        lbl_err.pack(pady=(6, 0))

        def _guardar():
            vals = {}
            for campo, widget in entries.items():
                if isinstance(widget, tk.StringVar):
                    vals[campo] = widget.get()
                else:
                    vals[campo] = widget.get().strip()

            # Validar obligatoriedad (contraseña es opcional en edición)
            for campo, val in vals.items():
                tipo = campos_especiales.get(campo, "texto")
                if tipo in ("readonly", "password"):
                    continue
                if not val:
                    lbl_err.config(text=f"⚠  El campo '{campo}' es obligatorio.")
                    return

            resultado = on_guardar(vals)
            if resultado is True:
                win.destroy()
            elif isinstance(resultado, str):
                lbl_err.config(text=f"✘  {resultado}")

        tk.Button(sf, text="Guardar", bg=AZUL, fg="white",
                  relief="flat", bd=0, cursor="hand2",
                  font=("Arial", 11, "bold"), width=24, height=2,
                  command=_guardar).pack(pady=22)

    # ─────────────────────────────────────────────────────────────────────────
    #  COMPONENTE: DIÁLOGO DE CONFIRMACIÓN DE ELIMINACIÓN
    # ─────────────────────────────────────────────────────────────────────────

    def _confirmar_eliminar(self, nombre: str, on_confirmar):
        win = tk.Toplevel(self.root)
        win.title("Confirmar eliminación")
        win.geometry("390x195")
        win.configure(bg=BLANCO)
        win.grab_set()
        win.resizable(False, False)

        tk.Label(win, text="⚠  Eliminar registro", bg=BLANCO, fg=ROJO,
                 font=("Arial", 14, "bold")).pack(pady=(24, 6))
        tk.Label(win,
                 text=f"¿Está seguro que desea eliminar\n\"{nombre}\"?",
                 bg=BLANCO, fg=TEXTO, font=("Arial", 11)).pack()

        bf = tk.Frame(win, bg=BLANCO)
        bf.pack(pady=18)

        def _confirmar():
            win.destroy()
            on_confirmar()

        tk.Button(bf, text="Eliminar", bg=ROJO, fg="white",
                  relief="flat", bd=0, width=12, height=2,
                  cursor="hand2", command=_confirmar).pack(side="left", padx=10)
        tk.Button(bf, text="Cancelar", bg=AZUL, fg="white",
                  relief="flat", bd=0, width=12, height=2,
                  cursor="hand2", command=win.destroy).pack(side="left", padx=10)

    # ═════════════════════════════════════════════════════════════════════════
    #  VISTA: ADMINISTRADORES
    # ═════════════════════════════════════════════════════════════════════════

    def _vista_administradores(self):
        self._limpiar_contenido()
        self._titulo_seccion("Gestión de Administradores")

        cols = ("RUT", "Nombre", "Correo", "Rol")

        def _cargar(tree, filtro=""):
            tree.delete(*tree.get_children())
            try:
                for a in DAOAdministrador().obtener_todo():
                    if not filtro or filtro.lower() in a.get_nombre().lower() \
                                  or filtro.lower() in a.get_rut().lower():
                        tree.insert("", "end",
                            values=(a.get_rut(), a.get_nombre(),
                                    a.get_correo(), a.get_rol()))
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        def _registrar():
            def _guardar(vals):
                try:
                    if not vals["Contraseña"]:
                        return "La contraseña es obligatoria al registrar."
                    h = Seguridad.encriptar_clave(vals["Contraseña"])
                    a = Administrador(None, vals["Nombre"], vals["RUT"],
                                      vals["Correo"], h, "Administrador")
                    DAOAdministrador().registrar(a)
                    messagebox.showinfo("Éxito", "Administrador registrado.")
                    _cargar(tree)
                    return True
                except Exception as ex:
                    return str(ex)

            self._abrir_formulario(
                "Registrar Administrador",
                ["Nombre", "RUT", "Correo", "Contraseña"],
                _guardar,
                campos_especiales={"Contraseña": "password"}
            )

        def _editar():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso",
                    "Seleccione un administrador para editar.")
                return
            rut = str(tree.item(sel[0])["values"][0])
            a   = DAOAdministrador().buscar(rut)
            if not a:
                messagebox.showerror("Error", "Administrador no encontrado.")
                return

            def _guardar(vals):
                try:
                    nombre = vals["Nombre"] or a.get_nombre()
                    correo = vals["Correo"] or a.get_correo()
                    h = (Seguridad.encriptar_clave(vals["Contraseña"])
                         if vals["Contraseña"] else a.get_contrasena())
                    act = Administrador(None, nombre, rut, correo,
                                        h, "Administrador")
                    DAOAdministrador().actualizar(act)
                    messagebox.showinfo("Éxito", "Administrador actualizado.")
                    _cargar(tree)
                    return True
                except Exception as ex:
                    return str(ex)

            self._abrir_formulario(
                "Editar Administrador",
                ["Nombre", "RUT", "Correo", "Contraseña"],
                _guardar,
                datos_iniciales={"Nombre": a.get_nombre(), "RUT": rut,
                                 "Correo": a.get_correo(), "Contraseña": ""},
                campos_especiales={"RUT": "readonly", "Contraseña": "password"}
            )

        def _eliminar():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso",
                    "Seleccione un administrador para eliminar.")
                return
            rut = str(tree.item(sel[0])["values"][0])
            nom = str(tree.item(sel[0])["values"][1])
            a   = DAOAdministrador().buscar(rut)

            def _ok():
                try:
                    DAOAdministrador().eliminar(a)
                    _cargar(tree)
                except Exception as ex:
                    messagebox.showerror("Error", str(ex))

            self._confirmar_eliminar(nom, _ok)

        self._barra_acciones(
            on_buscar=lambda f: _cargar(tree, f),
            on_registrar=_registrar,
            hint="Buscar por RUT o nombre..."
        )
        self._botones_tabla(_editar, _eliminar)
        tree = self._crear_treeview(cols)
        _cargar(tree)

    # ═════════════════════════════════════════════════════════════════════════
    #  VISTA: EMPLEADOS
    # ═════════════════════════════════════════════════════════════════════════

    def _vista_empleados(self):
        self._limpiar_contenido()
        self._titulo_seccion("Gestión de Empleados")

        cols = ("RUT", "Nombre", "Correo", "Rol",
                "Teléfono", "Salario", "Inicio Contrato", "Depto. ID")

        def _cargar(tree, filtro=""):
            tree.delete(*tree.get_children())
            try:
                for e in DAOEmpleado().obtener_todo():
                    if not filtro or filtro.lower() in e.get_nombre().lower() \
                                  or filtro.lower() in e.get_rut().lower():
                        tree.insert("", "end", values=(
                            e.get_rut(), e.get_nombre(), e.get_correo(),
                            e.get_rol(), e.get_telefono(), e.get_salario(),
                            e.get_inicio_contrato(), e.get_departamento()
                        ))
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        def _opts_deptos():
            try:
                return [f"{d.get_id()}:{d.get_nombre()}"
                        for d in DAODepartamento().obtener_todo()] \
                       or ["(sin departamentos)"]
            except Exception:
                return ["(sin departamentos)"]

        def _registrar():
            opts = _opts_deptos()

            def _guardar(vals):
                try:
                    if not vals["Contraseña"]:
                        return "La contraseña es obligatoria al registrar."
                    raw = vals["Departamento"]
                    if ":" not in raw:
                        return "Seleccione un departamento válido."
                    id_d = int(raw.split(":")[0])
                    h = Seguridad.encriptar_clave(vals["Contraseña"])
                    emp = Empleado(
                        None, vals["Nombre"], vals["RUT"], vals["Correo"],
                        h, "Empleado", vals["Teléfono"], vals["Salario"],
                        vals["Inicio Contrato (YYYY-MM-DD)"], id_d
                    )
                    DAOEmpleado().registrar(emp)
                    messagebox.showinfo("Éxito", "Empleado registrado.")
                    _cargar(tree)
                    return True
                except Exception as ex:
                    return str(ex)

            self._abrir_formulario(
                "Registrar Empleado",
                ["Nombre", "RUT", "Correo", "Contraseña", "Teléfono",
                 "Salario", "Inicio Contrato (YYYY-MM-DD)", "Departamento"],
                _guardar,
                campos_especiales={
                    "Contraseña":  "password",
                    "Departamento": "dropdown:" + ",".join(opts)
                }
            )

        def _editar():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso",
                    "Seleccione un empleado para editar.")
                return
            rut = str(tree.item(sel[0])["values"][0])
            e   = DAOEmpleado().buscar(rut)
            if not e:
                messagebox.showerror("Error", "Empleado no encontrado.")
                return

            opts = _opts_deptos()
            id_d_actual = str(e.get_departamento())
            dep_sel = next(
                (o for o in opts if o.startswith(id_d_actual + ":")),
                opts[0])

            def _guardar(vals):
                try:
                    nombre   = vals["Nombre"] or e.get_nombre()
                    correo   = vals["Correo"] or e.get_correo()
                    tel      = vals["Teléfono"] or e.get_telefono()
                    sal      = vals["Salario"] or e.get_salario()
                    inicio   = vals["Inicio Contrato (YYYY-MM-DD)"] or \
                               e.get_inicio_contrato()
                    h = (Seguridad.encriptar_clave(vals["Contraseña"])
                         if vals["Contraseña"] else e.get_contrasena())
                    raw = vals["Departamento"]
                    id_d = int(raw.split(":")[0]) if ":" in raw \
                           else e.get_departamento()
                    act = Empleado(None, nombre, rut, correo, h, "Empleado",
                                   tel, sal, inicio, id_d)
                    DAOEmpleado().actualizar(act)
                    messagebox.showinfo("Éxito", "Empleado actualizado.")
                    _cargar(tree)
                    return True
                except Exception as ex:
                    return str(ex)

            self._abrir_formulario(
                "Editar Empleado",
                ["Nombre", "RUT", "Correo", "Contraseña", "Teléfono",
                 "Salario", "Inicio Contrato (YYYY-MM-DD)", "Departamento"],
                _guardar,
                datos_iniciales={
                    "Nombre": e.get_nombre(), "RUT": rut,
                    "Correo": e.get_correo(), "Contraseña": "",
                    "Teléfono": e.get_telefono(), "Salario": e.get_salario(),
                    "Inicio Contrato (YYYY-MM-DD)": e.get_inicio_contrato(),
                    "Departamento": dep_sel
                },
                campos_especiales={
                    "RUT": "readonly",
                    "Contraseña": "password",
                    "Departamento": "dropdown:" + ",".join(opts)
                }
            )

        def _eliminar():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso",
                    "Seleccione un empleado para eliminar.")
                return
            rut = str(tree.item(sel[0])["values"][0])
            nom = str(tree.item(sel[0])["values"][1])
            e   = DAOEmpleado().buscar(rut)

            def _ok():
                try:
                    DAOEmpleado().eliminar(e)
                    _cargar(tree)
                except Exception as ex:
                    messagebox.showerror("Error", str(ex))

            self._confirmar_eliminar(nom, _ok)

        self._barra_acciones(
            on_buscar=lambda f: _cargar(tree, f),
            on_registrar=_registrar,
            hint="Buscar por RUT o nombre..."
        )
        self._botones_tabla(_editar, _eliminar)
        tree = self._crear_treeview(cols)
        _cargar(tree)

    # ═════════════════════════════════════════════════════════════════════════
    #  VISTA: DEPARTAMENTOS
    # ═════════════════════════════════════════════════════════════════════════

    def _vista_departamentos(self):
        self._limpiar_contenido()
        self._titulo_seccion("Gestión de Departamentos")

        cols = ("ID", "Nombre", "Gerente")

        def _cargar(tree, filtro=""):
            tree.delete(*tree.get_children())
            try:
                for d in DAODepartamento().obtener_todo():
                    if not filtro or filtro.lower() in d.get_nombre().lower() \
                                  or filtro.lower() in d.get_gerente().lower():
                        tree.insert("", "end",
                            values=(d.get_id(), d.get_nombre(), d.get_gerente()))
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        def _registrar():
            def _guardar(vals):
                try:
                    d = Departamento(None, vals["Nombre Departamento"],
                                     vals["Gerente"])
                    DAODepartamento().registrar(d)
                    messagebox.showinfo("Éxito", "Departamento registrado.")
                    _cargar(tree)
                    return True
                except Exception as ex:
                    return str(ex)

            self._abrir_formulario(
                "Registrar Departamento",
                ["Nombre Departamento", "Gerente"],
                _guardar
            )

        def _editar():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso",
                    "Seleccione un departamento para editar.")
                return
            nombre = str(tree.item(sel[0])["values"][1])
            d = DAODepartamento().buscar(nombre)
            if not d:
                messagebox.showerror("Error", "Departamento no encontrado.")
                return

            def _guardar(vals):
                try:
                    gerente = vals["Gerente"] or d.get_gerente()
                    act = Departamento(None, nombre, gerente)
                    DAODepartamento().actualizar(act)
                    messagebox.showinfo("Éxito", "Departamento actualizado.")
                    _cargar(tree)
                    return True
                except Exception as ex:
                    return str(ex)

            self._abrir_formulario(
                "Editar Departamento",
                ["Nombre Departamento", "Gerente"],
                _guardar,
                datos_iniciales={"Nombre Departamento": nombre,
                                 "Gerente": d.get_gerente()},
                campos_especiales={"Nombre Departamento": "readonly"}
            )

        def _eliminar():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso",
                    "Seleccione un departamento para eliminar.")
                return
            nombre = str(tree.item(sel[0])["values"][1])
            d = DAODepartamento().buscar(nombre)

            def _ok():
                try:
                    DAODepartamento().eliminar(d)
                    _cargar(tree)
                except Exception as ex:
                    messagebox.showerror("Error", str(ex))

            self._confirmar_eliminar(nombre, _ok)

        self._barra_acciones(
            on_buscar=lambda f: _cargar(tree, f),
            on_registrar=_registrar,
            hint="Buscar por nombre o gerente..."
        )
        self._botones_tabla(_editar, _eliminar)
        tree = self._crear_treeview(cols)
        _cargar(tree)

    # ═════════════════════════════════════════════════════════════════════════
    #  VISTA: PROYECTOS
    # ═════════════════════════════════════════════════════════════════════════

    def _vista_proyectos(self):
        self._limpiar_contenido()
        self._titulo_seccion("Gestión de Proyectos")

        cols = ("ID", "Nombre", "Descripción", "Fecha Inicio")

        def _cargar(tree, filtro=""):
            tree.delete(*tree.get_children())
            try:
                for p in DAOProyecto().obtener_todo():
                    if not filtro or filtro.lower() in p.get_nombre().lower():
                        tree.insert("", "end", values=(
                            p.get_id(), p.get_nombre(),
                            p.get_descripcion(), p.get_fecha_inicio()
                        ))
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        def _registrar():
            def _guardar(vals):
                try:
                    p = Proyecto(None, vals["Nombre Proyecto"],
                                 vals["Descripción"],
                                 vals["Fecha Inicio (YYYY-MM-DD)"])
                    DAOProyecto().registrar(p)
                    messagebox.showinfo("Éxito", "Proyecto registrado.")
                    _cargar(tree)
                    return True
                except Exception as ex:
                    return str(ex)

            self._abrir_formulario(
                "Registrar Proyecto",
                ["Nombre Proyecto", "Descripción", "Fecha Inicio (YYYY-MM-DD)"],
                _guardar
            )

        def _editar():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso",
                    "Seleccione un proyecto para editar.")
                return
            nombre = str(tree.item(sel[0])["values"][1])
            p = DAOProyecto().buscar(nombre)
            if not p:
                messagebox.showerror("Error", "Proyecto no encontrado.")
                return

            def _guardar(vals):
                try:
                    desc  = vals["Descripción"] or p.get_descripcion()
                    fecha = vals["Fecha Inicio (YYYY-MM-DD)"] or \
                            p.get_fecha_inicio()
                    act = Proyecto(None, nombre, desc, fecha)
                    DAOProyecto().actualizar(act)
                    messagebox.showinfo("Éxito", "Proyecto actualizado.")
                    _cargar(tree)
                    return True
                except Exception as ex:
                    return str(ex)

            self._abrir_formulario(
                "Editar Proyecto",
                ["Nombre Proyecto", "Descripción", "Fecha Inicio (YYYY-MM-DD)"],
                _guardar,
                datos_iniciales={
                    "Nombre Proyecto": nombre,
                    "Descripción": p.get_descripcion(),
                    "Fecha Inicio (YYYY-MM-DD)": p.get_fecha_inicio()
                },
                campos_especiales={"Nombre Proyecto": "readonly"}
            )

        def _eliminar():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso",
                    "Seleccione un proyecto para eliminar.")
                return
            nombre = str(tree.item(sel[0])["values"][1])

            def _ok():
                try:
                    DAOProyecto().eliminar(nombre)
                    _cargar(tree)
                except Exception as ex:
                    messagebox.showerror("Error", str(ex))

            self._confirmar_eliminar(nombre, _ok)

        self._barra_acciones(
            on_buscar=lambda f: _cargar(tree, f),
            on_registrar=_registrar,
            hint="Buscar por nombre..."
        )
        self._botones_tabla(_editar, _eliminar)
        tree = self._crear_treeview(cols)
        _cargar(tree)

    # ═════════════════════════════════════════════════════════════════════════
    #  VISTA: REGISTROS
    # ═════════════════════════════════════════════════════════════════════════

    def _vista_registros(self):
        self._limpiar_contenido()
        self._titulo_seccion("Gestión de Registros")

        cols = ("ID", "Fecha", "Hora", "Descripción", "ID Empleado", "ID Proyecto")

        def _cargar(tree, filtro=""):
            tree.delete(*tree.get_children())
            try:
                for r in DAORegistro().obtener_todo():
                    if not filtro \
                       or filtro.lower() in str(r.get_id()) \
                       or filtro.lower() in r.get_descripcion().lower():
                        tree.insert("", "end", values=(
                            r.get_id(), r.get_fecha(), r.get_hora(),
                            r.get_descripcion(),
                            r.get_empleado(), r.get_proyecto()
                        ))
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        def _opts_emp():
            try:
                return [f"{e.get_id()}:{e.get_nombre()}"
                        for e in DAOEmpleado().obtener_todo()] \
                       or ["(sin empleados)"]
            except Exception:
                return ["(sin empleados)"]

        def _opts_proy():
            try:
                return [f"{p.get_id()}:{p.get_nombre()}"
                        for p in DAOProyecto().obtener_todo()] \
                       or ["(sin proyectos)"]
            except Exception:
                return ["(sin proyectos)"]

        def _registrar():
            oe = _opts_emp()
            op = _opts_proy()

            def _guardar(vals):
                try:
                    re_ = vals["Empleado"]
                    rp_ = vals["Proyecto"]
                    if ":" not in re_ or ":" not in rp_:
                        return "Seleccione empleado y proyecto válidos."
                    id_e = int(re_.split(":")[0])
                    id_p = int(rp_.split(":")[0])
                    reg = Registro(None, vals["Fecha (YYYY-MM-DD)"],
                                   vals["Hora (HH:MM:SS)"],
                                   vals["Descripción"], id_e, id_p)
                    DAORegistro().registrar(reg)
                    messagebox.showinfo("Éxito", "Registro creado.")
                    _cargar(tree)
                    return True
                except Exception as ex:
                    return str(ex)

            self._abrir_formulario(
                "Registrar Actividad",
                ["Fecha (YYYY-MM-DD)", "Hora (HH:MM:SS)",
                 "Descripción", "Empleado", "Proyecto"],
                _guardar,
                campos_especiales={
                    "Empleado": "dropdown:" + ",".join(oe),
                    "Proyecto": "dropdown:" + ",".join(op)
                }
            )

        def _editar():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso",
                    "Seleccione un registro para editar.")
                return
            id_reg = int(tree.item(sel[0])["values"][0])
            r = DAORegistro().buscar(id_reg)
            if not r:
                messagebox.showerror("Error", "Registro no encontrado.")
                return

            oe = _opts_emp()
            op = _opts_proy()
            emp_sel  = next(
                (o for o in oe if o.startswith(str(r.get_empleado()) + ":")),
                oe[0])
            proy_sel = next(
                (o for o in op if o.startswith(str(r.get_proyecto()) + ":")),
                op[0])

            def _guardar(vals):
                try:
                    fecha = vals["Fecha (YYYY-MM-DD)"] or r.get_fecha()
                    hora  = vals["Hora (HH:MM:SS)"]    or r.get_hora()
                    desc  = vals["Descripción"]         or r.get_descripcion()
                    re_ = vals["Empleado"]
                    rp_ = vals["Proyecto"]
                    id_e = int(re_.split(":")[0]) if ":" in re_ \
                           else r.get_empleado()
                    id_p = int(rp_.split(":")[0]) if ":" in rp_ \
                           else r.get_proyecto()
                    act = Registro(id_reg, fecha, hora, desc, id_e, id_p)
                    DAORegistro().actualizar(act)
                    messagebox.showinfo("Éxito", "Registro actualizado.")
                    _cargar(tree)
                    return True
                except Exception as ex:
                    return str(ex)

            self._abrir_formulario(
                "Editar Registro",
                ["Fecha (YYYY-MM-DD)", "Hora (HH:MM:SS)",
                 "Descripción", "Empleado", "Proyecto"],
                _guardar,
                datos_iniciales={
                    "Fecha (YYYY-MM-DD)": r.get_fecha(),
                    "Hora (HH:MM:SS)": r.get_hora(),
                    "Descripción": r.get_descripcion(),
                    "Empleado": emp_sel,
                    "Proyecto": proy_sel
                },
                campos_especiales={
                    "Empleado": "dropdown:" + ",".join(oe),
                    "Proyecto": "dropdown:" + ",".join(op)
                }
            )

        def _eliminar():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Aviso",
                    "Seleccione un registro para eliminar.")
                return
            id_reg = int(tree.item(sel[0])["values"][0])

            def _ok():
                try:
                    DAORegistro().eliminar(id_reg)
                    _cargar(tree)
                except Exception as ex:
                    messagebox.showerror("Error", str(ex))

            self._confirmar_eliminar(f"Registro #{id_reg}", _ok)

        self._barra_acciones(
            on_buscar=lambda f: _cargar(tree, f),
            on_registrar=_registrar,
            hint="Buscar por ID o descripción..."
        )
        self._botones_tabla(_editar, _eliminar)
        tree = self._crear_treeview(cols)
        _cargar(tree)

    # ═════════════════════════════════════════════════════════════════════════
    #  VISTA: EXPORTAR EXCEL
    # ═════════════════════════════════════════════════════════════════════════

    def _vista_exportar(self):
        self._limpiar_contenido()
        self._titulo_seccion("Exportar Informes Excel")

        tk.Label(self.contenido,
                 text="Selecciona qué informe deseas generar:",
                 bg=FONDO, fg=GRIS, font=("Arial", 11)
                 ).pack(anchor="w", padx=30, pady=(0, 16))

        tarjetas = [
            ("👥  Empleados",     self._exportar_empleados,     AZUL,      "Exporta todos los empleados"),
            ("🏢  Departamentos", self._exportar_departamentos, "#7c3aed",  "Exporta todos los departamentos"),
            ("📋  Proyectos",     self._exportar_proyectos,     "#0891b2",  "Exporta todos los proyectos"),
            ("📝  Registros",     self._exportar_registros,     "#059669",  "Exporta todos los registros"),
        ]

        grid = tk.Frame(self.contenido, bg=FONDO)
        grid.pack(padx=30, pady=5, anchor="w")

        for i, (titulo, cmd, color, desc) in enumerate(tarjetas):
            card = tk.Frame(grid, bg=BLANCO, relief="flat", bd=0)
            card.grid(row=i // 2, column=i % 2,
                      padx=14, pady=12, sticky="ew",
                      ipadx=24, ipady=10)

            tk.Label(card, text=titulo, bg=BLANCO, fg=TEXTO,
                     font=("Arial", 13, "bold")).pack(pady=(18, 4), padx=20)
            tk.Label(card, text=desc + "\ncomo archivo .xlsx",
                     bg=BLANCO, fg=GRIS,
                     font=("Arial", 9), justify="center").pack(pady=(0, 8))
            tk.Button(card, text="Exportar", bg=color, fg="white",
                      relief="flat", bd=0, cursor="hand2",
                      font=("Arial", 10, "bold"), padx=22, pady=6,
                      command=cmd).pack(pady=(0, 18))

    # ── Helpers de exportación (lógica exacta del Main.py original) ──────────

    @staticmethod
    def _estilo_encabezado_excel(ws, columnas: list):
        fill   = PatternFill("solid", fgColor="1F4E79")
        fuente = Font(bold=True, color="FFFFFF", size=11)
        for idx, col in enumerate(columnas, 1):
            celda            = ws.cell(row=1, column=idx, value=col)
            celda.fill       = fill
            celda.font       = fuente
            celda.alignment  = Alignment(horizontal="center")
            ws.column_dimensions[get_column_letter(idx)].width = \
                max(len(col) + 6, 18)

    @staticmethod
    def _nombre_archivo(entidad: str) -> str:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"informe_{entidad}_{ts}.xlsx"

    def _exportar_empleados(self):
        try:
            empleados = DAOEmpleado().obtener_todo()
            if not empleados:
                messagebox.showinfo("Info",
                    "No hay empleados para exportar."); return
            wb = Workbook()
            ws = wb.active
            ws.title = "Empleados"
            cols = ["ID", "Nombre", "RUT", "Correo", "Rol",
                    "Teléfono", "Salario", "Inicio Contrato", "Departamento (ID)"]
            self._estilo_encabezado_excel(ws, cols)
            for e in empleados:
                ws.append([e.get_id(), e.get_nombre(), e.get_rut(),
                           e.get_correo(), e.get_rol(), e.get_telefono(),
                           e.get_salario(), e.get_inicio_contrato(),
                           e.get_departamento()])
            arch = self._nombre_archivo("empleados")
            wb.save(arch)
            messagebox.showinfo("Éxito", f"Informe guardado:\n{arch}")
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _exportar_departamentos(self):
        try:
            deptos = DAODepartamento().obtener_todo()
            if not deptos:
                messagebox.showinfo("Info",
                    "No hay departamentos para exportar."); return
            wb = Workbook()
            ws = wb.active
            ws.title = "Departamentos"
            cols = ["ID", "Nombre", "Gerente"]
            self._estilo_encabezado_excel(ws, cols)
            for d in deptos:
                ws.append([d.get_id(), d.get_nombre(), d.get_gerente()])
            arch = self._nombre_archivo("departamentos")
            wb.save(arch)
            messagebox.showinfo("Éxito", f"Informe guardado:\n{arch}")
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _exportar_proyectos(self):
        try:
            proyectos = DAOProyecto().obtener_todo()
            if not proyectos:
                messagebox.showinfo("Info",
                    "No hay proyectos para exportar."); return
            wb = Workbook()
            ws = wb.active
            ws.title = "Proyectos"
            cols = ["ID", "Nombre", "Descripción", "Fecha Inicio"]
            self._estilo_encabezado_excel(ws, cols)
            for p in proyectos:
                ws.append([p.get_id(), p.get_nombre(),
                           p.get_descripcion(), p.get_fecha_inicio()])
            arch = self._nombre_archivo("proyectos")
            wb.save(arch)
            messagebox.showinfo("Éxito", f"Informe guardado:\n{arch}")
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _exportar_registros(self):
        try:
            registros = DAORegistro().obtener_todo()
            if not registros:
                messagebox.showinfo("Info",
                    "No hay registros para exportar."); return
            wb = Workbook()
            ws = wb.active
            ws.title = "Registros"
            cols = ["ID", "Fecha", "Hora", "Descripción",
                    "ID Empleado", "ID Proyecto"]
            self._estilo_encabezado_excel(ws, cols)
            for r in registros:
                ws.append([r.get_id(), r.get_fecha(), r.get_hora(),
                           r.get_descripcion(),
                           r.get_empleado(), r.get_proyecto()])
            arch = self._nombre_archivo("registros")
            wb.save(arch)
            messagebox.showinfo("Éxito", f"Informe guardado:\n{arch}")
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    # ─────────────────────────────────────────────────────────────────────────
    #  ARRANQUE
    # ─────────────────────────────────────────────────────────────────────────

    def run(self):
        self.root.mainloop()


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    App().run()