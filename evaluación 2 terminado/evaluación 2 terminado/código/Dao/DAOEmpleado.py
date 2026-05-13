import mysql.connector
from conexiones import Conexion
from clases.Empleado import Empleado


class DAOEmpleado:
    def __init__(self):
        self.__conexion = Conexion()

    def registrar(self, e: Empleado):
        self.__conexion.conectar()
        sql = "INSERT INTO empleado (nombre, rut, correo, contrasena, rol, telefono, salario, inicio_contrato, Departamento_idDepartamento) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
        datos = (e.get_nombre(), e.get_rut(), e.get_correo(), e.get_contrasena(), e.get_rol(), e.get_telefono(), e.get_salario(), e.get_inicio_contrato(), e.get_departamento())
        self.__conexion.cursor.execute(sql, datos)
        self.__conexion.desconectar()

    def actualizar(self, e: Empleado):
        self.__conexion.conectar()
        sql = "UPDATE empleado SET nombre=%s, correo=%s, contrasena=%s, rol=%s, telefono=%s, salario=%s, inicio_contrato=%s, Departamento_idDepartamento=%s WHERE rut = %s"
        datos = (e.get_nombre(), e.get_correo(), e.get_contrasena(), e.get_rol(), e.get_telefono(), e.get_salario(), e.get_inicio_contrato(), e.get_departamento(), e.get_rut())
        self.__conexion.cursor.execute(sql, datos)
        self.__conexion.desconectar()

    def eliminar(self, e: Empleado):
        self.__conexion.conectar()
        sql = "DELETE FROM empleado WHERE rut = %s"
        datos = (e.get_rut(),)
        self.__conexion.cursor.execute(sql, datos)
        self.__conexion.desconectar() 

    def buscar(self, rut):
        self.__conexion.conectar()
        sql = "SELECT * FROM empleado WHERE rut = %s"
        datos = (rut,)
        self.__conexion.cursor.execute(sql, datos)
        r = self.__conexion.cursor.fetchone()
        self.__conexion.desconectar()
        
        if r != None:
            e = Empleado(r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9])
            return e
        return None

    def obtener_todo(self):
        self.__conexion.conectar()
        sql = "SELECT * FROM Empleado"
        self.__conexion.cursor.execute(sql)
        r = self.__conexion.cursor.fetchall()
        self.__conexion.desconectar()

        lista_emp = [] 
        for e in r:
            emp = Empleado(e[0], e[1], e[2], e[3], e[4], e[5], e[6], e[7], e[8], e[9])
            lista_emp.append(emp)
        return lista_emp