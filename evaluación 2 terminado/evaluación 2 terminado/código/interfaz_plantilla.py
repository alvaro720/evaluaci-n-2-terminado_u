import tkinter as tk

# =========================
# COLORES
# =========================
FONDO = "#f4f6fb"
MENU = "#0f172a"
AZUL = "#2563eb"
BLANCO = "#ffffff"
TEXTO = "#1e293b"
GRIS = "#94a3b8"
VERDE = "#22c55e"
ROJO = "#ef4444"

# =========================
# VENTANA
# =========================
root = tk.Tk()
root.title("Sistema Gestión")
root.geometry("1300x720")
root.configure(bg=FONDO)

# =========================
# SIDEBAR
# =========================
sidebar = tk.Frame(root, bg=MENU, width=230)
sidebar.place(x=0, y=0, relheight=1)

# =========================
# CONTENIDO
# =========================
contenido = tk.Frame(root, bg=FONDO)
contenido.place(x=230, y=0, relwidth=0.82, relheight=1)

# =========================
# LIMPIAR
# =========================
def limpiar():
    for widget in contenido.winfo_children():
        widget.destroy()

# =========================
# BOTON MENU
# =========================
def boton_menu(texto, comando):

    tk.Button(
        sidebar,
        text=texto,
        command=comando,
        bg=MENU,
        fg="white",
        activebackground=AZUL,
        activeforeground="white",
        relief="flat",
        font=("Arial", 11),
        anchor="w",
        padx=25,
        height=2,
        cursor="hand2",
        bd=0
    ).pack(fill="x", pady=2)

# =========================
# LOGIN
# =========================
def login():

    limpiar()

    for widget in sidebar.winfo_children():
        widget.destroy()

    frame = tk.Frame(contenido, bg=FONDO)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(
        frame,
        text="Iniciar Sesión",
        bg=FONDO,
        fg=TEXTO,
        font=("Arial", 28, "bold")
    ).pack(pady=25)

    tk.Label(
        frame,
        text="RUT",
        bg=FONDO,
        fg=TEXTO
    ).pack(anchor="w")

    tk.Entry(
        frame,
        width=35,
        font=("Arial", 11)
    ).pack(pady=10)

    tk.Label(
        frame,
        text="Contraseña",
        bg=FONDO,
        fg=TEXTO
    ).pack(anchor="w")

    tk.Entry(
        frame,
        show="*",
        width=35,
        font=("Arial", 11)
    ).pack(pady=10)

    tk.Button(
        frame,
        text="Ingresar Admin",
        bg=AZUL,
        fg="white",
        relief="flat",
        width=25,
        height=2,
        bd=0,
        cursor="hand2",
        command=panel_admin
    ).pack(pady=15)

    tk.Button(
        frame,
        text="Ingresar Empleado",
        bg=VERDE,
        fg="white",
        relief="flat",
        width=25,
        height=2,
        bd=0,
        cursor="hand2",
        command=panel_empleado
    ).pack()

# =========================
# TABLAS
# =========================
def crear_tabla(titulo, columnas, tipo):

    limpiar()

    tk.Label(
        contenido,
        text=titulo,
        bg=FONDO,
        fg=TEXTO,
        font=("Arial", 24, "bold")
    ).pack(anchor="w", padx=30, pady=20)

    barra = tk.Frame(contenido, bg=FONDO)
    barra.pack(fill="x", padx=30)

    tk.Entry(
        barra,
        width=35
    ).pack(side="left", padx=5)

    tk.Button(
        barra,
        text="Buscar",
        bg=AZUL,
        fg="white",
        relief="flat",
        width=10,
        bd=0
    ).pack(side="left")

    tk.Button(
        barra,
        text="Registrar",
        bg=AZUL,
        fg="white",
        relief="flat",
        width=12,
        bd=0,
        command=lambda: ventana_registrar(tipo)
    ).pack(side="right")

    if tipo == "Proyecto":

        tk.Button(
            barra,
            text="Asignar Proyecto",
            bg=VERDE,
            fg="white",
            relief="flat",
            width=18,
            bd=0,
            cursor="hand2",
            command=mostrar_form_asignacion
        ).pack(side="right", padx=10)

    tabla = tk.Frame(contenido, bg=BLANCO)
    tabla.pack(fill="both", expand=True, padx=30, pady=20)

    encabezado = tk.Frame(tabla, bg=BLANCO)
    encabezado.pack(fill="x", pady=10)

    for col in columnas:

        tk.Label(
            encabezado,
            text=col,
            bg=BLANCO,
            fg=GRIS,
            width=15,
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=5)

    for i in range(5):

        fila = tk.Frame(tabla, bg=BLANCO)
        fila.pack(fill="x", pady=6)

        for col in columnas:

            tk.Label(
                fila,
                text=f"Dato {i+1}",
                bg=BLANCO,
                fg=TEXTO,
                width=15
            ).pack(side="left", padx=5)

        tk.Button(
            fila,
            text="Editar",
            bg=VERDE,
            fg="white",
            relief="flat",
            width=8,
            bd=0,
            cursor="hand2",
            command=lambda t=tipo: ventana_editar(t)
        ).pack(side="left", padx=5)

        tk.Button(
            fila,
            text="Eliminar",
            bg=ROJO,
            fg="white",
            relief="flat",
            width=8,
            bd=0,
            cursor="hand2",
            command=confirmar_eliminar
        ).pack(side="left", padx=5)

# =========================
# ASIGNAR PROYECTO
# =========================
def mostrar_form_asignacion():

    limpiar()

    tk.Label(
        contenido,
        text="Asignar Proyecto",
        bg=FONDO,
        fg=TEXTO,
        font=("Arial", 24, "bold")
    ).pack(anchor="w", padx=30, pady=20)

    card = tk.Frame(contenido, bg=BLANCO)
    card.pack(fill="x", padx=30, pady=20)

    tk.Label(
        card,
        text="ID o Nombre del Proyecto",
        bg=BLANCO,
        fg=TEXTO,
        font=("Arial", 11, "bold")
    ).pack(anchor="w", padx=25, pady=(25, 8))

    tk.Entry(
        card,
        width=45,
        font=("Arial", 11)
    ).pack(anchor="w", padx=25)

    tk.Button(
        card,
        text="Asignar Empleados",
        bg=VERDE,
        fg="white",
        relief="flat",
        width=20,
        height=2,
        bd=0,
        cursor="hand2",
        command=mostrar_empleados_asignacion
    ).pack(anchor="w", padx=25, pady=20)

# =========================
# EMPLEADOS PARA ASIGNAR
# =========================
def mostrar_empleados_asignacion():

    limpiar()

    tk.Label(
        contenido,
        text="Asignar Empleados",
        bg=FONDO,
        fg=TEXTO,
        font=("Arial", 24, "bold")
    ).pack(anchor="w", padx=30, pady=20)

    # BARRA BUSQUEDA
    barra = tk.Frame(contenido, bg=FONDO)
    barra.pack(fill="x", padx=30)

    tk.Entry(
        barra,
        width=35
    ).pack(side="left", padx=5)

    tk.Button(
        barra,
        text="Buscar",
        bg=AZUL,
        fg="white",
        relief="flat",
        width=10,
        bd=0
    ).pack(side="left")

    # TABLA
    tabla = tk.Frame(contenido, bg=BLANCO)
    tabla.pack(fill="both", expand=True, padx=30, pady=20)

    encabezado = tk.Frame(tabla, bg=BLANCO)
    encabezado.pack(fill="x", pady=10)

    columnas = [
        "Empleado",
        "Departamento",
        ""
    ]

    for col in columnas:

        tk.Label(
            encabezado,
            text=col,
            bg=BLANCO,
            fg=GRIS,
            width=22,
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=5)

    empleados = [
        ("Juan Pérez", "Sistemas"),
        ("María Soto", "Ventas"),
        ("Carlos Díaz", "RRHH"),
        ("Ana Torres", "Marketing"),
        ("Luis Morales", "Soporte")
    ]

    for emp in empleados:

        fila = tk.Frame(tabla, bg=BLANCO)
        fila.pack(fill="x", pady=8)

        tk.Label(
            fila,
            text=emp[0],
            bg=BLANCO,
            fg=TEXTO,
            width=22
        ).pack(side="left", padx=5)

        tk.Label(
            fila,
            text=emp[1],
            bg=BLANCO,
            fg=TEXTO,
            width=22
        ).pack(side="left", padx=5)

        tk.Button(
            fila,
            text="Añadir",
            bg=VERDE,
            fg="white",
            relief="flat",
            width=10,
            bd=0,
            cursor="hand2"
        ).pack(side="left", padx=10)

# =========================
# REGISTRAR
# =========================
def ventana_registrar(tipo):

    limpiar()

    tk.Label(
        contenido,
        text=f"Registrar {tipo}",
        bg=FONDO,
        fg=TEXTO,
        font=("Arial", 24, "bold")
    ).pack(anchor="w", padx=30, pady=20)

    form = tk.Frame(contenido, bg=BLANCO)
    form.pack(padx=30, pady=20)

    campos = obtener_campos(tipo)

    for campo in campos:

        tk.Label(
            form,
            text=campo,
            bg=BLANCO,
            fg=TEXTO
        ).pack(anchor="w", padx=20, pady=(15, 5))

        tk.Entry(
            form,
            width=50
        ).pack(padx=20)

    tk.Button(
        form,
        text="Guardar",
        bg=AZUL,
        fg="white",
        relief="flat",
        width=20,
        height=2,
        bd=0
    ).pack(pady=25)

# =========================
# EDITAR
# =========================
def ventana_editar(tipo):

    limpiar()

    tk.Label(
        contenido,
        text=f"Editar {tipo}",
        bg=FONDO,
        fg=TEXTO,
        font=("Arial", 24, "bold")
    ).pack(anchor="w", padx=30, pady=20)

    form = tk.Frame(contenido, bg=BLANCO)
    form.pack(padx=30, pady=20)

    campos = obtener_campos(tipo)

    for campo in campos:

        tk.Label(
            form,
            text=campo,
            bg=BLANCO,
            fg=TEXTO
        ).pack(anchor="w", padx=20, pady=(15, 5))

        entry = tk.Entry(
            form,
            width=50
        )

        entry.pack(padx=20)
        entry.insert(0, "Dato actual")

    tk.Button(
        form,
        text="Guardar Cambios",
        bg=VERDE,
        fg="white",
        relief="flat",
        width=20,
        height=2,
        bd=0
    ).pack(pady=25)

# =========================
# CAMPOS
# =========================
def obtener_campos(tipo):

    if tipo == "Empleado":

        return [
            "Nombre",
            "RUT",
            "Correo",
            "Contraseña",
            "Teléfono",
            "Salario",
            "Departamento"
        ]

    elif tipo == "Administrador":

        return [
            "Nombre",
            "RUT",
            "Correo",
            "Contraseña"
        ]

    elif tipo == "Departamento":

        return [
            "Nombre Departamento",
            "Gerente"
        ]

    elif tipo == "Proyecto":

        return [
            "Nombre Proyecto",
            "Descripción",
            "Fecha Inicio"
        ]

    return []

# =========================
# ELIMINAR
# =========================
def confirmar_eliminar():

    v = tk.Toplevel(root)
    v.title("Eliminar")
    v.geometry("350x180")
    v.configure(bg=BLANCO)

    tk.Label(
        v,
        text="¿Deseas eliminar este registro?",
        bg=BLANCO,
        fg=TEXTO,
        font=("Arial", 13, "bold")
    ).pack(pady=30)

    botones = tk.Frame(v, bg=BLANCO)
    botones.pack()

    tk.Button(
        botones,
        text="Eliminar",
        bg=ROJO,
        fg="white",
        relief="flat",
        width=12,
        height=2,
        bd=0,
        command=v.destroy
    ).pack(side="left", padx=10)

    tk.Button(
        botones,
        text="Cancelar",
        bg=AZUL,
        fg="white",
        relief="flat",
        width=12,
        height=2,
        bd=0,
        command=v.destroy
    ).pack(side="left", padx=10)

# =========================
# PANEL ADMIN
# =========================
def panel_admin():

    for widget in sidebar.winfo_children():
        widget.destroy()

    tk.Label(
        sidebar,
        text="SGE",
        bg=MENU,
        fg="white",
        font=("Arial", 24, "bold")
    ).pack(pady=30)

    boton_menu(
        "Admin",
        lambda: crear_tabla(
            "Administradores",
            ("ID", "Nombre", "RUT", "Correo"),
            "Administrador"
        )
    )

    boton_menu(
        "Empleados",
        lambda: crear_tabla(
            "Empleados",
            ("ID", "Nombre", "RUT", "Departamento"),
            "Empleado"
        )
    )

    boton_menu(
        "Departamentos",
        lambda: crear_tabla(
            "Departamentos",
            ("ID", "Nombre", "Gerente"),
            "Departamento"
        )
    )

    boton_menu(
        "Proyectos",
        lambda: crear_tabla(
            "Proyectos",
            ("ID", "Proyecto", "Fecha"),
            "Proyecto"
        )
    )

    boton_menu("Cerrar Sesión", login)

    crear_tabla(
        "Administradores",
        ("ID", "Nombre", "RUT", "Correo"),
        "Administrador"
    )

# =========================
# PANEL EMPLEADO
# =========================
def panel_empleado():

    for widget in sidebar.winfo_children():
        widget.destroy()

    tk.Label(
        sidebar,
        text="Empleado",
        bg=MENU,
        fg="white",
        font=("Arial", 22, "bold")
    ).pack(pady=30)

    boton_menu("Mi Perfil", perfil_empleado)
    boton_menu("Registrar Tiempo", registrar_tiempo)
    boton_menu("Cerrar Sesión", login)

    perfil_empleado()

# =========================
# PERFIL EMPLEADO
# =========================
def perfil_empleado():

    limpiar()

    tk.Label(
        contenido,
        text="Mi Perfil",
        bg=FONDO,
        fg=TEXTO,
        font=("Arial", 24, "bold")
    ).pack(anchor="w", padx=30, pady=20)

    card = tk.Frame(contenido, bg=BLANCO)
    card.pack(fill="x", padx=30, pady=20)

    datos = [
        "Nombre: Juan Pérez",
        "Correo: juan@gmail.com",
        "Departamento: Sistemas"
    ]

    for dato in datos:

        tk.Label(
            card,
            text=dato,
            bg=BLANCO,
            fg=TEXTO,
            font=("Arial", 12)
        ).pack(anchor="w", padx=20, pady=15)

# =========================
# REGISTRAR TIEMPO
# =========================
def registrar_tiempo():

    limpiar()

    tk.Label(
        contenido,
        text="Registrar Tiempo",
        bg=FONDO,
        fg=TEXTO,
        font=("Arial", 24, "bold")
    ).pack(anchor="w", padx=30, pady=20)

    form = tk.Frame(contenido, bg=BLANCO)
    form.pack(padx=30, pady=20)

    campos = [
        "Proyecto",
        "Fecha",
        "Horas",
        "Descripción"
    ]

    for campo in campos:

        tk.Label(
            form,
            text=campo,
            bg=BLANCO,
            fg=TEXTO
        ).pack(anchor="w", padx=20, pady=(15, 5))

        tk.Entry(
            form,
            width=50
        ).pack(padx=20)

    tk.Button(
        form,
        text="Guardar Registro",
        bg=AZUL,
        fg="white",
        relief="flat",
        width=20,
        height=2,
        bd=0
    ).pack(pady=25)

# =========================
# INICIO
# =========================
login()

root.mainloop()