import os

from interfaz import Aplicacion

if os.path.exists("parqueadero.py"):
    from parqueadero import Parqueadero
#end if

def main():
    parqueadero = Parqueadero()
    parqueadero.cargar()
    app = Aplicacion(parqueadero)
    app.mainloop()
#end def

main()
