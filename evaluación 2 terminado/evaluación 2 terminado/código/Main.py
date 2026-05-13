
import os
import getpass
from datetime import datetime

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


from openpyxl            import Workbook
from openpyxl.styles     import Font, PatternFill, Alignment
from openpyxl.utils      import get_column_letter


# =============================================================
#   UTILIDADES DE CONSOLA
# =============================================================

def limpiar():
    """Limpia la terminal según el sistema operativo."""
    os.system("cls" if os.name == "nt" else "clear")


def separador(char: str = "═", ancho: int = 60):
    """Imprime una línea separadora."""
    print(char * ancho)


def titulo(texto: str):
    """Imprime un encabezado visual destacado."""
    print()
    separador()
    print(f"  {texto}")
    separador()


def pausar():
    """Detiene la ejecución hasta que el usuario presione Enter."""
    input("\n  Presione Enter para continuar...")


def pedir_contrasena(prompt: str = "  Contraseña: ") -> str:
    """
    Solicita contraseña ocultando la entrada en terminal.
    Usa getpass; si no está disponible cae a input normal.
    """
    try:
        return getpass.getpass(prompt)
    except Exception:
        return input(prompt)


def tabla_encabezado(columnas: list, anchos: list):
    """Imprime una fila de encabezado con columnas alineadas."""
    separador("-", 60)
    fila = "  "
    for col, ancho in zip(columnas, anchos):
        fila += f"{col:<{ancho}}"
    print(fila)
    separador("-", 60)


# =============================================================
#  SECCIÓN 3 — AUTENTICACIÓN Y CONTROL DE ACCESO
# =============================================================

def _verificar_clave(clave_plana: str, clave_almacenada: str) -> bool:
    """

    """
    try:
        return Seguridad.validar_clave(clave_plana, clave_almacenada)
    except Exception:
        return clave_plana == clave_almacenada


def login() -> tuple:
    """

    """
    limpiar()
    titulo("SISTEMA DE GESTIÓN — INICIO DE SESIÓN")

    rut   = input("  RUT       : ").strip()
    clave = pedir_contrasena("  Contraseña: ")

    # ── Buscar en tabla Administrador ─────────────────────────
    usuario = DAOAdministrador().buscar(rut)
    if usuario is not None:
        if _verificar_clave(clave, usuario.get_contrasena()):
            print(f"\n  ✔ Bienvenido/a, {usuario.get_nombre()} [Administrador]")
            pausar()
            return usuario, "Administrador"

    # ── Buscar en tabla Empleado ──────────────────────────────
    usuario = DAOEmpleado().buscar(rut)
    if usuario is not None:
        if _verificar_clave(clave, usuario.get_contrasena()):
            print(f"\n  ✔ Bienvenido/a, {usuario.get_nombre()} [Empleado]")
            pausar()
            return usuario, "Empleado"

    # ── Credenciales incorrectas ──────────────────────────────
    print("\n  ✘ RUT o contraseña incorrectos.")
    pausar()
    return None, None




def seleccionar_departamento() -> int:
    """

    """
    deptos = DAODepartamento().obtener_todo()
    if not deptos:
        print("\n  ✘ No hay departamentos registrados.")
        return None

    print("\n  ┌── Departamentos disponibles ──────────────────┐")
    tabla_encabezado(["#", "Nombre", "Gerente"], [5, 28, 25])
    for i, d in enumerate(deptos, 1):
        print(f"  {i:<5}{d.get_nombre():<28}{d.get_gerente():<25}")
    separador("-", 60)

    try:
        sel = int(input("  Seleccione número: ").strip()) - 1
        if 0 <= sel < len(deptos):

            return deptos[sel].get_id()
        print("  ✘ Selección fuera de rango.")
    except ValueError:
        print("  ✘ Entrada inválida.")
    return None


def seleccionar_empleado() -> int:
    """

    """
    empleados = DAOEmpleado().obtener_todo()
    if not empleados:
        print("\n  ✘ No hay empleados registrados.")
        return None

    print("\n  ┌── Empleados disponibles ──────────────────────┐")
    tabla_encabezado(["#", "Nombre", "RUT", "Rol"], [5, 22, 14, 14])
    for i, e in enumerate(empleados, 1):
        print(f"  {i:<5}{e.get_nombre():<22}{e.get_rut():<14}{e.get_rol():<14}")
    separador("-", 60)

    try:
        sel = int(input("  Seleccione número: ").strip()) - 1
        if 0 <= sel < len(empleados):
            # get_id() debe retornar el valor de idEmpleado
            return empleados[sel].get_id()
        print("  ✘ Selección fuera de rango.")
    except ValueError:
        print("  ✘ Entrada inválida.")
    return None


def seleccionar_proyecto() -> int:
    """
    """
    proyectos = DAOProyecto().obtener_todo()
    if not proyectos:
        print("\n  ✘ No hay proyectos registrados.")
        return None

    print("\n  ┌── Proyectos disponibles ──────────────────────┐")
    tabla_encabezado(["#", "Nombre", "Fecha Inicio"], [5, 30, 18])
    for i, p in enumerate(proyectos, 1):
        print(f"  {i:<5}{p.get_nombre():<30}{p.get_fecha_inicio():<18}")
    separador("-", 60)

    try:
        sel = int(input("  Seleccione número: ").strip()) - 1
        if 0 <= sel < len(proyectos):
            # get_id() debe retornar el valor de idProyecto
            return proyectos[sel].get_id()
        print("  ✘ Selección fuera de rango.")
    except ValueError:
        print("  ✘ Entrada inválida.")
    return None



def _aplicar_estilo_encabezado(ws, columnas: list):
    """
    Aplica estilo visual al encabezado de una hoja Excel:
    fondo azul oscuro, fuente blanca en negrita, centrado.
    Ajusta el ancho de cada columna automáticamente.
    """
    fill   = PatternFill("solid", fgColor="1F4E79")
    fuente = Font(bold=True, color="FFFFFF", size=11)
    for col_idx, nombre_col in enumerate(columnas, 1):
        celda = ws.cell(row=1, column=col_idx, value=nombre_col)
        celda.fill      = fill
        celda.font      = fuente
        celda.alignment = Alignment(horizontal="center")
        ws.column_dimensions[get_column_letter(col_idx)].width = max(len(nombre_col) + 6, 18)


def _generar_nombre_archivo(entidad: str) -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"informe_{entidad}_{ts}.xlsx"


def exportar_empleados():
    titulo("EXPORTAR INFORME — EMPLEADOS")
    empleados = DAOEmpleado().obtener_todo()
    if not empleados:
        print("  ✘ No hay empleados para exportar."); pausar(); return

    wb = Workbook()
    ws = wb.active
    ws.title = "Empleados"

    columnas = ["ID", "Nombre", "RUT", "Correo", "Rol",
                "Teléfono", "Salario", "Inicio Contrato", "Departamento (ID)"]
    _aplicar_estilo_encabezado(ws, columnas)

    for e in empleados:
        ws.append([
            e.get_id(), e.get_nombre(), e.get_rut(), e.get_correo(),
            e.get_rol(), e.get_telefono(), e.get_salario(),
            e.get_inicio_contrato(), e.get_departamento()
        ])

    archivo = _generar_nombre_archivo("empleados")
    wb.save(archivo)
    print(f"\n  ✔ Informe guardado como: {archivo}")
    pausar()


def exportar_departamentos():
    titulo("EXPORTAR INFORME — DEPARTAMENTOS")
    deptos = DAODepartamento().obtener_todo()
    if not deptos:
        print("  ✘ No hay departamentos para exportar."); pausar(); return

    wb = Workbook()
    ws = wb.active
    ws.title = "Departamentos"

    columnas = ["ID", "Nombre", "Gerente"]
    _aplicar_estilo_encabezado(ws, columnas)

    for d in deptos:
        ws.append([d.get_id(), d.get_nombre(), d.get_gerente()])

    archivo = _generar_nombre_archivo("departamentos")
    wb.save(archivo)
    print(f"\n  ✔ Informe guardado como: {archivo}")
    pausar()


def exportar_proyectos():
    titulo("EXPORTAR INFORME — PROYECTOS")
    proyectos = DAOProyecto().obtener_todo()
    if not proyectos:
        print("  ✘ No hay proyectos para exportar."); pausar(); return

    wb = Workbook()
    ws = wb.active
    ws.title = "Proyectos"

    columnas = ["ID", "Nombre", "Descripción", "Fecha Inicio"]
    _aplicar_estilo_encabezado(ws, columnas)

    for p in proyectos:
        ws.append([p.get_id(), p.get_nombre(),
                   p.get_descripcion(), p.get_fecha_inicio()])

    archivo = _generar_nombre_archivo("proyectos")
    wb.save(archivo)
    print(f"\n  ✔ Informe guardado como: {archivo}")
    pausar()


def exportar_registros():
    titulo("EXPORTAR INFORME — REGISTROS")
    registros = DAORegistro().obtener_todo()
    if not registros:
        print("  ✘ No hay registros para exportar."); pausar(); return

    wb = Workbook()
    ws = wb.active
    ws.title = "Registros"

    columnas = ["ID", "Fecha", "Hora", "Descripción",
                "ID Empleado", "ID Proyecto"]
    _aplicar_estilo_encabezado(ws, columnas)

    for r in registros:
        ws.append([r.get_id(), r.get_fecha(), r.get_hora(),
                   r.get_descripcion(), r.get_empleado(), r.get_proyecto()])

    archivo = _generar_nombre_archivo("registros")
    wb.save(archivo)
    print(f"\n  ✔ Informe guardado como: {archivo}")
    pausar()


def menu_exportar():
    opciones = {
        "1": ("Exportar Empleados",     exportar_empleados),
        "2": ("Exportar Departamentos", exportar_departamentos),
        "3": ("Exportar Proyectos",     exportar_proyectos),
        "4": ("Exportar Registros",     exportar_registros),
        "0": ("Volver",                 None),
    }
    while True:
        titulo("EXPORTAR INFORMES — EXCEL")
        for k, (desc, _) in opciones.items():
            print(f"  [{k}] {desc}")
        op = input("\n  Opción: ").strip()
        if op == "0":
            break
        elif op in opciones and opciones[op][1]:
            opciones[op][1]()
        else:
            print("  ✘ Opción no válida.")



def admin_registrar():
    titulo("REGISTRAR ADMINISTRADOR")
    nombre = input("  Nombre : ").strip()
    rut    = input("  RUT    : ").strip()
    correo = input("  Correo : ").strip()
    clave  = pedir_contrasena("  Contraseña: ")

    rol = "Administrador"

    # Encriptar contraseña antes de persistir
    clave_hash = Seguridad.encriptar_clave(clave)

    a = Administrador(None, nombre, rut, correo, clave_hash, rol)
    DAOAdministrador().registrar(a)
    print("\n  ✔ Administrador registrado correctamente.")
    pausar()


def admin_actualizar():
    titulo("ACTUALIZAR ADMINISTRADOR")
    rut = input("  RUT del administrador a modificar: ").strip()
    a   = DAOAdministrador().buscar(rut)
    if not a:
        print("  ✘ Administrador no encontrado."); pausar(); return

    print(f"\n  Datos actuales → Nombre: {a.get_nombre()} | Correo: {a.get_correo()}")
    nombre = input("  Nuevo nombre (Enter para mantener): ").strip() or a.get_nombre()
    correo = input("  Nuevo correo (Enter para mantener): ").strip() or a.get_correo()
    clave  = pedir_contrasena("  Nueva contraseña (Enter para mantener): ")

    clave_hash = Seguridad.encriptar_clave(clave) if clave else a.get_contrasena()

    actualizado = Administrador(None, nombre, rut, correo, clave_hash, "Administrador")
    DAOAdministrador().actualizar(actualizado)
    print("\n  ✔ Administrador actualizado correctamente.")
    pausar()


def admin_eliminar():
    titulo("ELIMINAR ADMINISTRADOR")
    rut = input("  RUT del administrador a eliminar: ").strip()
    a   = DAOAdministrador().buscar(rut)
    if not a:
        print("  ✘ Administrador no encontrado."); pausar(); return

    if input(f"  ¿Confirmar eliminación de '{a.get_nombre()}'? (s/n): ").lower() == "s":
        DAOAdministrador().eliminar(a)
        print("\n  ✔ Administrador eliminado.")
    else:
        print("  Operación cancelada.")
    pausar()


def admin_buscar():
    titulo("BUSCAR ADMINISTRADOR")
    rut = input("  RUT: ").strip()
    a   = DAOAdministrador().buscar(rut)
    if a:
        print(f"\n  Nombre : {a.get_nombre()}")
        print(f"  RUT    : {a.get_rut()}")
        print(f"  Correo : {a.get_correo()}")
        print(f"  Rol    : {a.get_rol()}")
    else:
        print("  ✘ Administrador no encontrado.")
    pausar()


def admin_listar():
    titulo("LISTADO DE ADMINISTRADORES")
    admins = DAOAdministrador().obtener_todo()
    if not admins:
        print("  No hay administradores registrados.")
    else:
        tabla_encabezado(["RUT", "Nombre", "Correo", "Rol"], [15, 20, 25, 15])
        for a in admins:
            print(f"  {a.get_rut():<15}{a.get_nombre():<20}"
                  f"{a.get_correo():<25}{a.get_rol():<15}")
    pausar()


def menu_crud_administrador():
    opciones = {
        "1": ("Registrar administrador", admin_registrar),
        "2": ("Actualizar administrador", admin_actualizar),
        "3": ("Eliminar administrador",   admin_eliminar),
        "4": ("Buscar administrador",     admin_buscar),
        "5": ("Listar administradores",   admin_listar),
        "0": ("Volver", None),
    }
    while True:
        titulo("GESTIÓN DE ADMINISTRADORES")
        for k, (desc, _) in opciones.items():
            print(f"  [{k}] {desc}")
        op = input("\n  Opción: ").strip()
        if op == "0":
            break
        elif op in opciones and opciones[op][1]:
            opciones[op][1]()
        else:
            print("  ✘ Opción no válida.")




def depto_registrar():
    titulo("REGISTRAR DEPARTAMENTO")
    nombre  = input("  Nombre del departamento: ").strip()
    gerente = input("  Nombre del gerente     : ").strip()

    d = Departamento(None, nombre, gerente)
    DAODepartamento().registrar(d)
    print("\n  ✔ Departamento registrado correctamente.")
    pausar()


def depto_actualizar():
    titulo("ACTUALIZAR DEPARTAMENTO")
    nombre = input("  Nombre del departamento a modificar: ").strip()
    d      = DAODepartamento().buscar(nombre)
    if not d:
        print("  ✘ Departamento no encontrado."); pausar(); return

    print(f"\n  Gerente actual: {d.get_gerente()}")
    gerente = input("  Nuevo gerente (Enter para mantener): ").strip() or d.get_gerente()

    actualizado = Departamento(None, nombre, gerente)
    DAODepartamento().actualizar(actualizado)
    print("\n  ✔ Departamento actualizado correctamente.")
    pausar()


def depto_eliminar():
    titulo("ELIMINAR DEPARTAMENTO")
    nombre = input("  Nombre del departamento a eliminar: ").strip()
    d      = DAODepartamento().buscar(nombre)
    if not d:
        print("  ✘ Departamento no encontrado."); pausar(); return

    if input(f"  ¿Confirmar eliminación de '{d.get_nombre()}'? (s/n): ").lower() == "s":
        DAODepartamento().eliminar(d)
        print("\n  ✔ Departamento eliminado.")
    else:
        print("  Operación cancelada.")
    pausar()


def depto_buscar():
    titulo("BUSCAR DEPARTAMENTO")
    nombre = input("  Nombre: ").strip()
    d      = DAODepartamento().buscar(nombre)
    if d:
        print(f"\n  Nombre  : {d.get_nombre()}")
        print(f"  Gerente : {d.get_gerente()}")
    else:
        print("  ✘ Departamento no encontrado.")
    pausar()


def depto_listar():
    titulo("LISTADO DE DEPARTAMENTOS")
    deptos = DAODepartamento().obtener_todo()
    if not deptos:
        print("  No hay departamentos registrados.")
    else:
        tabla_encabezado(["Nombre", "Gerente"], [30, 25])
        for d in deptos:
            print(f"  {d.get_nombre():<30}{d.get_gerente():<25}")
    pausar()


def menu_departamento():
    opciones = {
        "1": ("Registrar departamento", depto_registrar),
        "2": ("Actualizar departamento", depto_actualizar),
        "3": ("Eliminar departamento",   depto_eliminar),
        "4": ("Buscar departamento",     depto_buscar),
        "5": ("Listar departamentos",    depto_listar),
        "0": ("Volver", None),
    }
    while True:
        titulo("GESTIÓN DE DEPARTAMENTOS")
        for k, (desc, _) in opciones.items():
            print(f"  [{k}] {desc}")
        op = input("\n  Opción: ").strip()
        if op == "0":
            break
        elif op in opciones and opciones[op][1]:
            opciones[op][1]()
        else:
            print("  ✘ Opción no válida.")


def emp_registrar():
    titulo("REGISTRAR EMPLEADO")
    nombre   = input("  Nombre   : ").strip()
    rut      = input("  RUT      : ").strip()
    correo   = input("  Correo   : ").strip()
    clave    = pedir_contrasena("  Contraseña: ")
    telefono        = input("  Teléfono        : ").strip()
    salario         = input("  Salario         : ").strip()
    inicio_contrato = input("  Inicio contrato (YYYY-MM-DD): ").strip()

    rol = "Empleado"

    clave_hash = Seguridad.encriptar_clave(clave)

    print("\n  Seleccione el departamento del empleado:")
    id_depto = seleccionar_departamento()
    if id_depto is None:
        print("  ✘ Operación cancelada: departamento requerido.")
        pausar(); return

    e = Empleado(None, nombre, rut, correo, clave_hash, rol,
                 telefono, salario, inicio_contrato, id_depto)
    DAOEmpleado().registrar(e)
    print("\n  ✔ Empleado registrado correctamente.")
    pausar()


def emp_actualizar():
    titulo("ACTUALIZAR EMPLEADO")
    rut = input("  RUT del empleado a modificar: ").strip()
    e   = DAOEmpleado().buscar(rut)
    if not e:
        print("  ✘ Empleado no encontrado."); pausar(); return

    print(f"\n  Datos actuales → Nombre: {e.get_nombre()} | Correo: {e.get_correo()}")
    nombre          = input("  Nuevo nombre          (Enter para mantener): ").strip() or e.get_nombre()
    correo          = input("  Nuevo correo          (Enter para mantener): ").strip() or e.get_correo()
    clave           = pedir_contrasena("  Nueva contraseña      (Enter para mantener): ")
    telefono        = input("  Nuevo teléfono        (Enter para mantener): ").strip() or e.get_telefono()
    salario         = input("  Nuevo salario         (Enter para mantener): ").strip() or e.get_salario()
    inicio_contrato = input("  Nuevo inicio contrato (Enter para mantener): ").strip() or e.get_inicio_contrato()

    clave_hash = Seguridad.encriptar_clave(clave) if clave else e.get_contrasena()

    print(f"\n  Departamento actual (ID): {e.get_departamento()}")
    if input("  ¿Cambiar departamento? (s/n): ").lower() == "s":
        id_depto = seleccionar_departamento() or e.get_departamento()
    else:
        id_depto = e.get_departamento()

    actualizado = Empleado(None, nombre, rut, correo, clave_hash, "Empleado",
                           telefono, salario, inicio_contrato, id_depto)
    DAOEmpleado().actualizar(actualizado)
    print("\n  ✔ Empleado actualizado correctamente.")
    pausar()


def emp_eliminar():
    titulo("ELIMINAR EMPLEADO")
    rut = input("  RUT del empleado a eliminar: ").strip()
    e   = DAOEmpleado().buscar(rut)
    if not e:
        print("  ✘ Empleado no encontrado."); pausar(); return

    if input(f"  ¿Confirmar eliminación de '{e.get_nombre()}'? (s/n): ").lower() == "s":
        DAOEmpleado().eliminar(e)
        print("\n  ✔ Empleado eliminado.")
    else:
        print("  Operación cancelada.")
    pausar()


def emp_buscar():
    titulo("BUSCAR EMPLEADO")
    rut = input("  RUT: ").strip()
    e   = DAOEmpleado().buscar(rut)
    if e:
        print(f"\n  Nombre          : {e.get_nombre()}")
        print(f"  RUT             : {e.get_rut()}")
        print(f"  Correo          : {e.get_correo()}")
        print(f"  Rol             : {e.get_rol()}")
        print(f"  Teléfono        : {e.get_telefono()}")
        print(f"  Salario         : {e.get_salario()}")
        print(f"  Inicio contrato : {e.get_inicio_contrato()}")
        print(f"  Departamento ID : {e.get_departamento()}")
    else:
        print("  ✘ Empleado no encontrado.")
    pausar()


def emp_listar():
    titulo("LISTADO DE EMPLEADOS")
    empleados = DAOEmpleado().obtener_todo()
    if not empleados:
        print("  No hay empleados registrados.")
    else:
        tabla_encabezado(["RUT", "Nombre", "Rol", "Depto. (ID)"], [14, 22, 12, 12])
        for e in empleados:
            print(f"  {e.get_rut():<14}{e.get_nombre():<22}"
                  f"{e.get_rol():<12}{str(e.get_departamento()):<12}")
    pausar()


def menu_empleado():
    opciones = {
        "1": ("Registrar empleado", emp_registrar),
        "2": ("Actualizar empleado", emp_actualizar),
        "3": ("Eliminar empleado",   emp_eliminar),
        "4": ("Buscar empleado",     emp_buscar),
        "5": ("Listar empleados",    emp_listar),
        "0": ("Volver", None),
    }
    while True:
        titulo("GESTIÓN DE EMPLEADOS")
        for k, (desc, _) in opciones.items():
            print(f"  [{k}] {desc}")
        op = input("\n  Opción: ").strip()
        if op == "0":
            break
        elif op in opciones and opciones[op][1]:
            opciones[op][1]()
        else:
            print("  ✘ Opción no válida.")


def proy_registrar():
    titulo("REGISTRAR PROYECTO")
    nombre       = input("  Nombre      : ").strip()
    descripcion  = input("  Descripción : ").strip()
    fecha_inicio = input("  Fecha inicio (YYYY-MM-DD): ").strip()

    # ID omitido → autoincrementable en BD
    p = Proyecto(None, nombre, descripcion, fecha_inicio)
    DAOProyecto().registrar(p)
    print("\n  ✔ Proyecto registrado correctamente.")
    pausar()


def proy_actualizar():
    titulo("ACTUALIZAR PROYECTO")
    nombre = input("  Nombre del proyecto a modificar: ").strip()
    p      = DAOProyecto().buscar(nombre)
    if not p:
        print("  ✘ Proyecto no encontrado."); pausar(); return

    print(f"\n  Descripción actual  : {p.get_descripcion()}")
    print(f"  Fecha inicio actual : {p.get_fecha_inicio()}")
    descripcion  = input("  Nueva descripción  (Enter para mantener): ").strip() or p.get_descripcion()
    fecha_inicio = input("  Nueva fecha inicio (Enter para mantener): ").strip() or p.get_fecha_inicio()

    actualizado = Proyecto(None, nombre, descripcion, fecha_inicio)
    DAOProyecto().actualizar(actualizado)
    print("\n  ✔ Proyecto actualizado correctamente.")
    pausar()


def proy_eliminar():
    titulo("ELIMINAR PROYECTO")
    nombre = input("  Nombre del proyecto a eliminar: ").strip()
    p      = DAOProyecto().buscar(nombre)
    if not p:
        print("  ✘ Proyecto no encontrado."); pausar(); return

    if input(f"  ¿Confirmar eliminación de '{p.get_nombre()}'? (s/n): ").lower() == "s":
        DAOProyecto().eliminar(nombre)
        print("\n  ✔ Proyecto eliminado.")
    else:
        print("  Operación cancelada.")
    pausar()


def proy_buscar():
    titulo("BUSCAR PROYECTO")
    nombre = input("  Nombre: ").strip()
    p      = DAOProyecto().buscar(nombre)
    if p:
        print(f"\n  Nombre       : {p.get_nombre()}")
        print(f"  Descripción  : {p.get_descripcion()}")
        print(f"  Fecha inicio : {p.get_fecha_inicio()}")
    else:
        print("  ✘ Proyecto no encontrado.")
    pausar()


def proy_listar():
    titulo("LISTADO DE PROYECTOS")
    proyectos = DAOProyecto().obtener_todo()
    if not proyectos:
        print("  No hay proyectos registrados.")
    else:
        tabla_encabezado(["Nombre", "Descripción", "Fecha Inicio"], [25, 22, 15])
        for p in proyectos:
            print(f"  {p.get_nombre():<25}{p.get_descripcion():<22}"
                  f"{p.get_fecha_inicio():<15}")
    pausar()


def menu_proyecto():
    opciones = {
        "1": ("Registrar proyecto", proy_registrar),
        "2": ("Actualizar proyecto", proy_actualizar),
        "3": ("Eliminar proyecto",   proy_eliminar),
        "4": ("Buscar proyecto",     proy_buscar),
        "5": ("Listar proyectos",    proy_listar),
        "0": ("Volver", None),
    }
    while True:
        titulo("GESTIÓN DE PROYECTOS")
        for k, (desc, _) in opciones.items():
            print(f"  [{k}] {desc}")
        op = input("\n  Opción: ").strip()
        if op == "0":
            break
        elif op in opciones and opciones[op][1]:
            opciones[op][1]()
        else:
            print("  ✘ Opción no válida.")



def reg_registrar():
    titulo("REGISTRAR ACTIVIDAD")
    fecha       = input("  Fecha       (YYYY-MM-DD): ").strip()
    hora        = input("  Hora        (HH:MM:SS) : ").strip()
    descripcion = input("  Descripción            : ").strip()

    # FK: mostrar empleados disponibles y solicitar selección
    print("\n  Seleccione el empleado asociado al registro:")
    id_empleado = seleccionar_empleado()
    if id_empleado is None:
        print("  ✘ Operación cancelada: empleado requerido.")
        pausar(); return

    # FK: mostrar proyectos disponibles y solicitar selección
    print("\n  Seleccione el proyecto asociado al registro:")
    id_proyecto = seleccionar_proyecto()
    if id_proyecto is None:
        print("  ✘ Operación cancelada: proyecto requerido.")
        pausar(); return

    # ID omitido → autoincrementable en BD
    r = Registro(None, fecha, hora, descripcion, id_empleado, id_proyecto)
    DAORegistro().registrar(r)
    print("\n  ✔ Registro creado correctamente.")
    pausar()


def reg_actualizar():
    titulo("ACTUALIZAR REGISTRO")
    try:
        id_reg = int(input("  ID del registro a modificar: ").strip())
    except ValueError:
        print("  ✘ ID inválido."); pausar(); return

    r = DAORegistro().buscar(id_reg)
    if not r:
        print("  ✘ Registro no encontrado."); pausar(); return

    print(f"\n  Fecha: {r.get_fecha()} | Hora: {r.get_hora()} | Descripción: {r.get_descripcion()}")
    fecha       = input("  Nueva fecha       (Enter para mantener): ").strip() or r.get_fecha()
    hora        = input("  Nueva hora        (Enter para mantener): ").strip() or r.get_hora()
    descripcion = input("  Nueva descripción (Enter para mantener): ").strip() or r.get_descripcion()

    # FK: ofrecer cambio de empleado con lista disponible
    print(f"\n  Empleado actual (ID): {r.get_empleado()}")
    if input("  ¿Cambiar empleado? (s/n): ").lower() == "s":
        id_empleado = seleccionar_empleado() or r.get_empleado()
    else:
        id_empleado = r.get_empleado()

    # FK: ofrecer cambio de proyecto con lista disponible
    print(f"\n  Proyecto actual (ID): {r.get_proyecto()}")
    if input("  ¿Cambiar proyecto? (s/n): ").lower() == "s":
        id_proyecto = seleccionar_proyecto() or r.get_proyecto()
    else:
        id_proyecto = r.get_proyecto()

    actualizado = Registro(id_reg, fecha, hora, descripcion, id_empleado, id_proyecto)
    DAORegistro().actualizar(actualizado)
    print("\n  ✔ Registro actualizado correctamente.")
    pausar()


def reg_eliminar():
    titulo("ELIMINAR REGISTRO")
    try:
        id_reg = int(input("  ID del registro a eliminar: ").strip())
    except ValueError:
        print("  ✘ ID inválido."); pausar(); return

    r = DAORegistro().buscar(id_reg)
    if not r:
        print("  ✘ Registro no encontrado."); pausar(); return

    if input(f"  ¿Confirmar eliminación del registro #{id_reg}? (s/n): ").lower() == "s":
        DAORegistro().eliminar(id_reg)
        print("\n  ✔ Registro eliminado.")
    else:
        print("  Operación cancelada.")
    pausar()


def reg_buscar():
    titulo("BUSCAR REGISTRO")
    try:
        id_reg = int(input("  ID del registro: ").strip())
    except ValueError:
        print("  ✘ ID inválido."); pausar(); return

    r = DAORegistro().buscar(id_reg)
    if r:
        print(f"\n  ID          : {r.get_id()}")
        print(f"  Fecha       : {r.get_fecha()}")
        print(f"  Hora        : {r.get_hora()}")
        print(f"  Descripción : {r.get_descripcion()}")
        print(f"  ID Empleado : {r.get_empleado()}")
        print(f"  ID Proyecto : {r.get_proyecto()}")
    else:
        print("  ✘ Registro no encontrado.")
    pausar()


def reg_listar():
    titulo("LISTADO DE REGISTROS")
    registros = DAORegistro().obtener_todo()
    if not registros:
        print("  No hay registros.")
    else:
        tabla_encabezado(["ID", "Fecha", "Hora", "ID Emp.", "ID Proy."],
                         [8, 14, 12, 10, 10])
        for r in registros:
            print(f"  {str(r.get_id()):<8}{r.get_fecha():<14}{r.get_hora():<12}"
                  f"{str(r.get_empleado()):<10}{str(r.get_proyecto()):<10}")
    pausar()


def menu_registro():
    opciones = {
        "1": ("Registrar actividad", reg_registrar),
        "2": ("Actualizar registro", reg_actualizar),
        "3": ("Eliminar registro",   reg_eliminar),
        "4": ("Buscar registro",     reg_buscar),
        "5": ("Listar registros",    reg_listar),
        "0": ("Volver", None),
    }
    while True:
        titulo("GESTIÓN DE REGISTROS")
        for k, (desc, _) in opciones.items():
            print(f"  [{k}] {desc}")
        op = input("\n  Opción: ").strip()
        if op == "0":
            break
        elif op in opciones and opciones[op][1]:
            opciones[op][1]()
        else:
            print("  ✘ Opción no válida.")




def menu_administrador(usuario):

    opciones = {
        "1": ("Gestión de Administradores", menu_crud_administrador),
        "2": ("Gestión de Empleados",       menu_empleado),
        "3": ("Gestión de Departamentos",   menu_departamento),
        "4": ("Gestión de Proyectos",       menu_proyecto),
        "5": ("Gestión de Registros",       menu_registro),
        "6": ("Exportar informes Excel",    menu_exportar),
        "0": ("Cerrar sesión",              None),
    }
    while True:
        limpiar()
        titulo(f"MENÚ ADMINISTRADOR — {usuario.get_nombre()}")
        for k, (desc, _) in opciones.items():
            print(f"  [{k}] {desc}")
        op = input("\n  Opción: ").strip()
        if op == "0":
            print("\n  Sesión cerrada correctamente.")
            pausar()
            break
        elif op in opciones and opciones[op][1]:
            opciones[op][1]()
        else:
            print("  ✘ Opción no válida.")
            pausar()


def menu_empleado_sesion(usuario):
    """

    """
    while True:
        limpiar()
        titulo(f"MENÚ EMPLEADO — {usuario.get_nombre()}")
        print("  [1] Gestión de Registros")
        print("  [0] Cerrar sesión")
        op = input("\n  Opción: ").strip()
        if op == "0":
            print("\n  Sesión cerrada correctamente.")
            pausar()
            break
        elif op == "1":
            menu_registro()
        else:
            print("  ✘ Opción no válida.")
            pausar()


def main():

    while True:
        limpiar()
        titulo("SISTEMA DE GESTIÓN")
        print("  [1] Iniciar sesión")
        print("  [0] Salir del sistema")
        op = input("\n  Opción: ").strip()

        if op == "0":
            print("\n  ¡Hasta luego!\n")
            break

        elif op == "1":
            usuario, rol = login()

            # Redirigir al menú correspondiente según el rol autenticado
            if rol == "Administrador":
                menu_administrador(usuario)
            elif rol == "Empleado":
                menu_empleado_sesion(usuario)
            # Si login() retornó (None, None), el error ya fue mostrado
            # y el bucle vuelve al menú de inicio automáticamente.

        else:
            print("  ✘ Opción no válida.")
            pausar()






if __name__ == "__main__":
    main()