"""Lógica principal del parqueadero: entradas, salidas, tarifas y celdas."""
from datetime import datetime

from modelos import Automovil, Motocicleta, Celda, Registro
from estrategias import (EstrategiaCobro, TarifaPlana, TarifaPorMinutos,
                         TarifaNocturna, TarifaConvenio)
from persistencia import AlmacenJSON

FORMATO_FECHA = "%Y-%m-%d %H:%M"
TIPOS_VALIDOS = ["Automovil", "Motocicleta"]
ZONAS = {"A": "Automovil", "M": "Motocicleta"}

# Clave que se guarda en el JSON -> clase de la estrategia
POLITICAS = {
    "minutos": TarifaPorMinutos,
    "plana": TarifaPlana,
    "nocturna": TarifaNocturna,
    "convenio": TarifaConvenio,
}


class Parqueadero:
    """Lógica del negocio. No importa tkinter."""

    def __init__(self, ruta="parkcontrol.json"):
        self.__almacen = AlmacenJSON(ruta)
        self.__celdas = []
        self.__activos = []
        self.__historial = []
        self.__tarifas = {}
        self.__politica = TarifaPorMinutos()
        self.__contador = 1
        self.__aplicar(self.__almacen.estado_inicial())

    # ------------------------------------------------------------
    # Persistencia
    # ------------------------------------------------------------
    def cargar(self):
        datos = self.__almacen.cargar()
        try:
            self.__aplicar(datos)
        except (KeyError, ValueError, TypeError):
            print("Aviso: los datos guardados no son válidos, "
                  "se usa el estado inicial.")
            self.__aplicar(self.__almacen.estado_inicial())

    def guardar(self):
        celdas = []
        for c in self.__celdas:
            celdas.append({
                "id": c.get_id(),
                "zona": c.get_zona(),
                "tipo_permitido": c.get_tipo_permitido(),
                "activa": c.get_activa(),
                "placa": c.get_placa_ocupante(),
            })
        activos = []
        for r in self.__activos:
            activos.append(self.__registro_a_dict(r))
        historial = []
        for r in self.__historial:
            historial.append(self.__registro_a_dict(r))
        datos = {
            "politica_activa": self.__clave_politica(),
            "tarifas": dict(self.__tarifas),
            "celdas": celdas,
            "activos": activos,
            "historial": historial,
            "contador_tickets": self.__contador,
        }
        return self.__almacen.guardar(datos)

    def __registro_a_dict(self, r):
        datos = {"numero_ticket": r.get_numero_ticket(),
                 "placa": r.get_placa(),
                 "tipo": r.get_tipo(),
                 "celda": r.get_celda(),
                 "hora_entrada": r.get_hora_entrada().strftime(FORMATO_FECHA)}
        if r.get_hora_salida() is not None:
            datos["hora_salida"] = r.get_hora_salida().strftime(FORMATO_FECHA)
            datos["monto"] = r.get_monto()
        return datos

    def __aplicar(self, datos):
        """Construye todo en variables locales y asigna al final, así un
        dato dañado no deja el parqueadero a medias."""
        clase = POLITICAS.get(datos["politica_activa"], TarifaPorMinutos)
        politica = clase()

        tarifas = {"Automovil": Automovil("X").tarifa_base(),
                   "Motocicleta": Motocicleta("X").tarifa_base()}
        for tipo in TIPOS_VALIDOS:
            valor = datos["tarifas"].get(tipo)
            if isinstance(valor, int) and valor > 0:
                tarifas[tipo] = valor

        celdas = []
        for d in datos["celdas"]:
            c = Celda(d["id"], d["zona"], d["tipo_permitido"])
            if d.get("placa", "") != "":
                c.ocupar(d["placa"])
            if not d.get("activa", True):
                c.desactivar()
            celdas.append(c)

        activos = []
        for d in datos["activos"]:
            activos.append(Registro(
                d["numero_ticket"], d["placa"], d["tipo"], d["celda"],
                datetime.strptime(d["hora_entrada"], FORMATO_FECHA)))

        historial = []
        for d in datos["historial"]:
            r = Registro(
                d["numero_ticket"], d["placa"], d["tipo"], d["celda"],
                datetime.strptime(d["hora_entrada"], FORMATO_FECHA))
            r.cerrar(datetime.strptime(d["hora_salida"], FORMATO_FECHA),
                     d["monto"])
            historial.append(r)

        contador = int(datos["contador_tickets"])
        for r in activos + historial:
            contador = max(contador, r.get_numero_ticket() + 1)

        self.__politica = politica
        self.__tarifas = tarifas
        self.__celdas = celdas
        self.__activos = activos
        self.__historial = historial
        self.__contador = contador

    # ------------------------------------------------------------
    # Consultas
    # ------------------------------------------------------------
    def get_celdas(self):
        return list(self.__celdas)

    def get_tarifas(self):
        return dict(self.__tarifas)

    def get_politica(self):
        return self.__politica

    def get_historial(self):
        return list(self.__historial)

    def get_activos(self):
        return list(self.__activos)

    def ocupacion(self):
        """Devuelve {zona: (libres, ocupadas)} solo con celdas activas."""
        resumen = {}
        for c in self.__celdas:
            if not c.get_activa():
                continue
            libres, ocupadas = resumen.get(c.get_zona(), (0, 0))
            if c.esta_libre():
                libres += 1
            else:
                ocupadas += 1
            resumen[c.get_zona()] = (libres, ocupadas)
        return resumen

    def ingresos_del_dia(self):
        hoy = datetime.now().date()
        total = 0
        for r in self.__historial:
            if r.get_hora_salida().date() == hoy:
                total += r.get_monto()
        return total

    def buscar_activo(self, texto):
        texto = str(texto).strip()
        for r in self.__activos:            # primero por placa
            if r.get_placa() == texto.upper():
                return r
        for r in self.__activos:            # después por número de ticket
            if str(r.get_numero_ticket()) == texto:
                return r
        return None

    # ------------------------------------------------------------
    # Entradas y salidas
    # ------------------------------------------------------------
    def registrar_entrada(self, placa, tipo):
        """Devuelve (True, registro) si la entrada se registró, o (False, mensaje) si no."""
        if placa is None or placa == "" or " " in placa:
            return False, "La placa no puede estar vacía ni contener espacios."
        placa = placa.upper()
        if tipo not in TIPOS_VALIDOS:
            return False, "El tipo de vehículo debe ser Automóvil o Motocicleta."
        for r in self.__activos:            # RN01
            if r.get_placa() == placa:
                return False, "La placa {} ya está dentro del parqueadero.".format(placa)
        for c in self.__celdas:             # RN02 y RN10
            if c.acepta(tipo) and c.esta_libre():
                c.ocupar(placa)
                ahora = datetime.now().replace(second=0, microsecond=0)
                r = Registro(self.__contador, placa, tipo, c.get_id(), ahora)
                self.__contador += 1
                self.__activos.append(r)
                return True, r
        return False, "Parqueadero lleno: no hay celdas libres para {}.".format(tipo)

    def calcular_cobro(self, r):
        """Devuelve (minutos, monto) según la política activa, a esta hora."""
        return self.__cobro_en(r, datetime.now())

    def registrar_salida(self, r):
        """Devuelve (True, registro) si la salida se registró, o (False, mensaje) si no."""
        if r not in self.__activos:
            return False, "Ese vehículo ya no está en el parqueadero."
        ahora = datetime.now()
        minutos, monto = self.__cobro_en(r, ahora)
        r.cerrar(ahora, monto)
        for c in self.__celdas:
            if c.get_id() == r.get_celda():
                c.liberar()
        self.__activos.remove(r)
        self.__historial.append(r)
        return True, r

    def __cobro_en(self, r, ahora):
        if r.get_tipo() == "Automovil":
            v = Automovil(r.get_placa())
        else:
            v = Motocicleta(r.get_placa())
        v.set_hora_entrada(r.get_hora_entrada())
        minutos = v.minutos_hasta(ahora)
        # La tarifa sale de la administración, no de tarifa_base() fija
        monto = self.__politica.calcular(
            minutos, self.__tarifas[r.get_tipo()], ahora)
        return minutos, monto

    # ------------------------------------------------------------
    # Administración
    # ------------------------------------------------------------
    def editar_tarifa(self, tipo, valor):
        """Devuelve (True, valor) si se actualizó la tarifa, o (False, mensaje) si no."""
        if tipo not in self.__tarifas:
            return False, "El tipo de vehículo no es válido."
        if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
            return False, "La tarifa debe ser un entero mayor que cero."
        self.__tarifas[tipo] = valor
        return True, valor

    def cambiar_politica(self, estrategia):
        """Devuelve (True, estrategia) si se cambió la política, o (False, mensaje) si no."""
        if not isinstance(estrategia, EstrategiaCobro) or \
                type(estrategia) not in POLITICAS.values():
            return False, "La política de cobro no es válida."
        self.__politica = estrategia
        return True, estrategia

    def agregar_celda(self, zona):
        """Devuelve (True, celda) si se agregó la celda, o (False, mensaje) si no."""
        if zona not in ZONAS:
            return False, "La zona debe ser A (automóviles) o M (motocicletas)."
        mayor_id = 0
        for c in self.__celdas:
            if c.get_id() > mayor_id:
                mayor_id = c.get_id()
        nuevo_id = mayor_id + 1
        c = Celda(nuevo_id, zona, ZONAS[zona])
        self.__celdas.append(c)
        return True, c

    def desactivar_celda(self, id_celda):
        """Devuelve (True, celda) si se desactivó la celda, o (False, mensaje) si no."""
        for c in self.__celdas:
            if c.get_id() == id_celda:
                if not c.get_activa():
                    return False, "La celda {} ya está desactivada.".format(id_celda)
                if c.desactivar():
                    return True, c
                return False, "No se puede desactivar una celda ocupada."
        return False, "La celda {} no existe.".format(id_celda)

    def __clave_politica(self):
        for clave, clase in POLITICAS.items():
            if type(self.__politica) is clase:
                return clave
        return "minutos"