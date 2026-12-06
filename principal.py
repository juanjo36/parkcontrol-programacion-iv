"""Punto de entrada de ParkControl."""
from interfaz import Aplicacion
from parqueadero import Parqueadero


def main():
    parqueadero = Parqueadero()
    parqueadero.cargar()
    app = Aplicacion(parqueadero)
    app.mainloop()


main()
