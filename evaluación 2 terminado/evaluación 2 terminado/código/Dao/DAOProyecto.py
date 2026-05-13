import mysql.connector
from conexiones import Conexion
from clases.Proyecto import Proyecto


class DAOProyecto:
    def __init__(self):
        self.__conexion = Conexion()

    def registrar(self, p: Proyecto):
        self.__conexion.conectar()
        sql = "INSERT INTO proyecto (nombre, descripcion, fecha_inicio) VALUES (%s, %s, %s)"
        datos = (p.get_nombre(), p.get_descripcion(), p.get_fecha_inicio())
        self.__conexion.cursor.execute(sql, datos)
        self.__conexion.desconectar()

    def actualizar(self, p: Proyecto):
        self.__conexion.conectar()
        sql = "UPDATE proyecto SET descripcion=%s, fecha_inicio=%s WHERE nombre=%s"
        datos = (p.get_descripcion(), p.get_fecha_inicio(), p.get_nombre())
        self.__conexion.cursor.execute(sql, datos)
        self.__conexion.desconectar()

    def eliminar(self, nombre):
        self.__conexion.conectar()
        sql = "DELETE FROM proyecto WHERE nombre = %s"
        datos = (nombre,)
        self.__conexion.cursor.execute(sql, datos)
        self.__conexion.desconectar()

    def buscar(self, nombre):
        self.__conexion.conectar()
        sql = "SELECT idProyecto, nombre, descripcion, fecha_inicio FROM proyecto WHERE nombre = %s"
        datos = (nombre,)
        self.__conexion.cursor.execute(sql, datos)
        r = self.__conexion.cursor.fetchone() # Guardamos el resultado en 'r'
        self.__conexion.desconectar()
        
        if r != None:
            # Creamos el objeto usando los índices de 'r'
            p = Proyecto(r[0], r[1], r[2], r[3])
            return p
        return None

    def obtener_todo(self):
        self.__conexion.conectar()
        sql = "SELECT * FROM proyecto"
        self.__conexion.cursor.execute(sql)
        r = self.__conexion.cursor.fetchall()
        self.__conexion.desconectar()

        lista_proy = [] # Nombre de lista claro para evitar conflictos
        for p in r:
            pro = Proyecto(p[0], p[1], p[2], p[3])
            lista_proy.append(pro)    
        return lista_proy