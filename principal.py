"""Punto de entrada de ParkControl."""
from interfaz import Aplicacion
from parqueadero import Parqueadero

if os.path.exists("parqueadero.py"):
    from parqueadero import Parqueadero
#end if

def main():
    parqueadero = Parqueadero()
    parqueadero.cargar()
    app = Aplicacion(parqueadero)
    app.mainloop()


main()
