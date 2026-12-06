"""Clases de vehículos, celdas y registros del parqueadero."""
from datetime import datetime

class Vehiculo:
    """Representa un vehículo que ingresa al parqueadero."""

    def __init__(self, placa):
        self.__placa = ""
        self.__hora_entrada = None
        self.set_placa(placa)

    def get_placa(self):
        return self.__placa

    def set_placa(self, valor):
        if valor != "" and " " not in valor:
            self.__placa = valor.upper()
        else:
            print("Placa no valida, se conserva el valor anterior")

    def get_hora_entrada(self):
        return self.__hora_entrada

    def set_hora_entrada(self, valor):
        if isinstance(valor, datetime):
            self.__hora_entrada = valor
        else:
            print("La hora de entrada debe ser una fecha valida")

    def tipo(self):
        return "Vehiculo"

    def tarifa_base(self):
        return 0

    def minutos_hasta(self, hora_salida):
        """Devuelve los minutos enteros transcurridos desde la entrada hasta hora_salida."""
        diferencia = hora_salida - self.__hora_entrada
        return int(diferencia.total_seconds() // 60)

    def calcular_tarifa(self, minutos, politica, hora_salida):
        """Calcula el cobro usando la política indicada y la tarifa base del vehículo."""
        return politica.calcular(minutos, self.tarifa_base(), hora_salida)

class Automovil(Vehiculo):
    """Vehículo tipo automóvil con tarifa base por defecto."""

    def tipo(self):
        return "Automovil"

    def tarifa_base(self):
        return 3000

class Motocicleta(Vehiculo):
    """Vehículo tipo motocicleta con tarifa base por defecto."""

    def tipo(self):
        return "Motocicleta"

    def tarifa_base(self):
        return 1500

class Celda:
    """Espacio del parqueadero asignado a una zona y tipo de vehículo."""

    def __init__(self, id_celda, zona, tipo_permitido):
        self.__id = id_celda
        self.__zona = zona
        self.__tipo_permitido = tipo_permitido
        self.__placa_ocupante = ""
        self.__activa = True

    def get_id(self):
        return self.__id

    def get_zona(self):
        return self.__zona

    def get_tipo_permitido(self):
        return self.__tipo_permitido

    def get_placa_ocupante(self):
        return self.__placa_ocupante

    def get_activa(self):
        return self.__activa

    def esta_libre(self):
        return self.__activa and self.__placa_ocupante == ""

    def acepta(self, tipo):
        return self.__tipo_permitido == tipo

    def ocupar(self, placa):
        """Asigna la placa a la celda y devuelve True, o False si no está libre."""
        if self.esta_libre():
            self.__placa_ocupante = placa
            return True
        print("La celda no esta libre")
        return False

    def liberar(self):
        self.__placa_ocupante = ""

    def desactivar(self):
        """Desactiva la celda y devuelve True, o False si está ocupada."""
        if self.__placa_ocupante == "":
            self.__activa = False
            return True
        print("No se puede desactivar una celda ocupada")
        return False

class Registro:
    """Ticket de ingreso y salida de un vehículo en el parqueadero."""

    def __init__(self, numero_ticket, placa, tipo, celda, hora_entrada):
        self.__numero_ticket = numero_ticket
        self.__placa = placa
        self.__tipo = tipo
        self.__celda = celda
        self.__hora_entrada = hora_entrada
        self.__hora_salida = None
        self.__monto = 0

    def get_numero_ticket(self):
        return self.__numero_ticket

    def get_placa(self):
        return self.__placa

    def get_tipo(self):
        return self.__tipo

    def get_celda(self):
        return self.__celda

    def get_hora_entrada(self):
        return self.__hora_entrada

    def get_hora_salida(self):
        return self.__hora_salida

    def get_monto(self):
        return self.__monto

    def cerrar(self, hora_salida, monto):
        self.__hora_salida = hora_salida
        self.__monto = monto