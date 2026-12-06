"""Estrategias de cobro del parqueadero según la política activa."""


class EstrategiaCobro:
    """Clase base para las políticas de cálculo de tarifa."""

    def calcular(self, minutos, tarifa_hora, hora_salida):
        """Calcula el monto a cobrar según los minutos, tarifa por hora y hora de salida."""
        raise NotImplementedError

    def nombre(self):
        return "Base"

class TarifaPlana(EstrategiaCobro):
    """Cobra una tarifa fija sin importar el tiempo de permanencia."""

    def calcular(self, minutos, tarifa_hora, hora_salida):
        """Cobra el equivalente a dos horas de tarifa base."""
        return tarifa_hora * 2

    def nombre(self):
        return "Plana"

class TarifaPorMinutos(EstrategiaCobro):
    """Cobra de forma proporcional al tiempo exacto en minutos."""

    def calcular(self, minutos, tarifa_hora, hora_salida):
        """Cobra proporcionalmente a los minutos usando la tarifa por hora redondeada."""
        return round(minutos * tarifa_hora / 60)

    def nombre(self):
        return "Por minutos"

class TarifaNocturna(EstrategiaCobro):
    """Cobra por minutos con recargo nocturno entre las 20:00 y las 06:00."""

    def calcular(self, minutos, tarifa_hora, hora_salida):
        """Cobra por minutos y aplica un recargo del 50% si la salida es nocturna."""
        valor = minutos * tarifa_hora / 60
        hora = hora_salida.hour
        if hora >= 20 or hora < 6:
            valor = valor * 1.5
        return round(valor)

    def nombre(self):
        return "Nocturna"

class TarifaConvenio(EstrategiaCobro):
    """Cobra por minutos aplicando descuento de convenio."""

    def calcular(self, minutos, tarifa_hora, hora_salida):
        """Cobra por minutos con un 20% de descuento sobre el valor normal."""
        return round(minutos * tarifa_hora / 60 * 0.8)

    def nombre(self):
        return "Convenio"