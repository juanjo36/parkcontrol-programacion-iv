import json
import os
import shutil


class AlmacenJSON:
    """Lee y escribe parkcontrol.json. No conoce las reglas del negocio."""

    CLAVES = ["politica_activa", "tarifas", "celdas", "activos",
              "historial", "contador_tickets"]

    def __init__(self, ruta="parkcontrol.json"):
        self.__ruta = ruta

    def get_ruta(self):
        return self.__ruta

    def existe(self):
        return os.path.exists(self.__ruta)

    def estado_inicial(self):
        # Una celda de cada tipo y tarifas por defecto
        return {
            "politica_activa": "minutos",
            "tarifas": {"Automovil": 3000, "Motocicleta": 1500},
            "celdas": [
                {"id": 1, "zona": "A", "tipo_permitido": "Automovil",
                 "activa": True, "placa": ""},
                {"id": 2, "zona": "M", "tipo_permitido": "Motocicleta",
                 "activa": True, "placa": ""},
            ],
            "activos": [],
            "historial": [],
            "contador_tickets": 1,
        }

    def estado_valido(self, datos):
        if not isinstance(datos, dict):
            return False
        for clave in self.CLAVES:
            if clave not in datos:
                return False
        if not isinstance(datos["tarifas"], dict):
            return False
        for clave in ["celdas", "activos", "historial"]:
            if not isinstance(datos[clave], list):
                return False
        return True

    def cargar(self):
        """Devuelve siempre un diccionario con el estado completo."""
        if not self.existe():
            datos = self.estado_inicial()
            self.guardar(datos)
            return datos

        try:
            with open(self.__ruta, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except (ValueError, OSError):
            datos = None

        if datos is None:
            print("Aviso: parkcontrol.json está vacío o dañado, "
                  "se usa el estado inicial.")
            self.__respaldar()
            return self.estado_inicial()
        if not self.estado_valido(datos):
            print("Aviso: a parkcontrol.json le faltan datos, "
                  "se usa el estado inicial.")
            self.__respaldar()
            return self.estado_inicial()
        return datos

    def guardar(self, datos):
        """Escribe primero en un temporal para no dañar el archivo."""
        temporal = self.__ruta + ".tmp"
        try:
            with open(temporal, "w", encoding="utf-8") as archivo:
                json.dump(datos, archivo, indent=2, ensure_ascii=False)
            os.replace(temporal, self.__ruta)
            return True
        except OSError:
            print("No se pudo guardar parkcontrol.json")
            return False

    def __respaldar(self):
        # Copia del archivo problemático (el .gitignore ya ignora *.json.bak)
        try:
            if os.path.getsize(self.__ruta) > 0:
                shutil.copy(self.__ruta, self.__ruta + ".bak")
        except OSError:
            pass
