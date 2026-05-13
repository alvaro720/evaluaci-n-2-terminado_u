import mysql.connector
from conexiones import Conexion
from clases.Registro import Registro

class DAORegistro:
    def __init__(self):
        self.__conexion = Conexion()

    def registrar(self, r: Registro):
        self.__conexion.conectar()
        sql = "INSERT INTO registro (fecha, hora, descripcion, Empleado_idEmpleado, Proyecto_idProyecto) VALUES (%s, %s, %s, %s, %s)"
        datos = (r.get_fecha(), r.get_hora(), r.get_descripcion(), r.get_empleado(), r.get_proyecto())
        self.__conexion.cursor.execute(sql, datos)
        ##
        self.__conexion.desconectar()

    def actualizar(self, r: Registro):
        self.__conexion.conectar()
        sql = "UPDATE registro SET fecha=%s, hora=%s, descripcion=%s, Empleado_idEmpleado=%s, Proyecto_idProyecto=%s WHERE idRegistro=%s"
        datos = (r.get_fecha(), r.get_hora(), r.get_descripcion(), r.get_empleado(), r.get_proyecto(), r.get_id())
        self.__conexion.cursor.execute(sql, datos)
        ##
        self.__conexion.desconectar()

    def eliminar(self, id):
        self.__conexion.conectar()
        sql = "DELETE FROM registro WHERE idRegistro = %s"
        datos = (id,)
        self.__conexion.cursor.execute(sql, datos)
        ##
        self.__conexion.desconectar()

    def buscar(self, id):
        self.__conexion.conectar()
        sql = "SELECT * FROM registro WHERE idRegistro = %s"
        datos = (id,)
        self.__conexion.cursor.execute(sql, datos )
        r = self.__conexion.cursor.fetchone()
        self.__conexion.desconectar()
        
        if r is not None:
            return Registro(r[0], r[1], r[2], r[3], r[4], r[5])
        return None

    def obtener_todo(self):
        self.__conexion.conectar()
        sql = "SELECT * FROM registro"
        self.__conexion.cursor.execute(sql)
        resultados = self.__conexion.cursor.fetchall()
        self.__conexion.desconectar()
        
        registros = []
        for reg in resultados:
            obj = Registro(reg[0], reg[1], reg[2], reg[3], reg[4], reg[5])
            registros.append(obj)
        return registros
    