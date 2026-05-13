import mysql.connector
from conexiones import Conexion
from clases.Departamento import Departamento

class DAODepartamento:
    def __init__(self):
        self.__conexion = Conexion()

    def registrar(self,d:Departamento):
        self.__conexion.conectar()

        sql = "INSERT INTO departamento (nombre, gerente) VALUES (%s, %s)"
        datos = (d.get_nombre(),d.get_gerente())
        self.__conexion.cursor.execute(sql,datos)
        self.__conexion.desconectar()

    def actualizar(self,d:Departamento):
        self.__conexion.conectar()
        sql = "UPDATE departamento SET gerente=%s WHERE nombre=%s"
        datos = (d.get_gerente(),d.get_nombre())
        self.__conexion.cursor.execute(sql,datos)
        self.__conexion.desconectar()

    def eliminar(self,d:Departamento):
        self.__conexion.conectar()
        sql = "DELETE FROM departamento WHERE nombre = %s"
        datos = (d.get_nombre(),)
        self.__conexion.cursor.execute(sql,datos)
        self.__conexion.desconectar()

    def buscar(self,nombre):
        self.__conexion.conectar()
        sql = "SELECT * FROM Departamento WHERE nombre = %s"
        datos = (nombre,)
        self.__conexion.cursor.execute(sql,datos)
        r = self.__conexion.cursor.fetchone()
        self.__conexion.desconectar()
        if r != None:
            d = Departamento(r[0],r[1],r[2])
            return d

    def obtener_todo(self):
        self.__conexion.conectar()
        sql = "SELECT * FROM Departamento"
        self.__conexion.cursor.execute(sql)
        r = self.__conexion.cursor.fetchall()
        self.__conexion.desconectar()
        departamentos = [] 
        for d in r:
            depto = Departamento(d[0],d[1],d[2])
            departamentos.append(depto)
        return departamentos



