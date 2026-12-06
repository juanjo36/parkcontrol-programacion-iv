# ParkControl

Sistema para gestionar un parqueadero, desarrollado como trabajo final de Programación IV en la Universidad Tecnológica de Pereira. Permite registrar entradas, asignar celdas por zona, cobrar salidas según la política activa, administrar tarifas y celdas, y consultar la ocupación y el historial de pagos.

## Integrantes

- Esteban Piernagorda Gonzalez
- Fernando Sebastian Erazo Goyes
- Juan Jose Jaramillo Tamayo

## Requisitos

- Python 3.
- Biblioteca tkinter. Viene incluida con Python en Windows y macOS. En Linux puede instalarse con: `sudo apt install python3-tk`

## Cómo ejecutar

Desde la carpeta del proyecto, ejecutar:

```bash
python3 principal.py
```

En Windows puede usarse `python` en lugar de `python3`. El archivo `parkcontrol.json` se crea automáticamente la primera vez que se ejecuta el programa.

## Pantallas

- **Panel principal**: ocupación por zona, ingresos del día y accesos a entrada, salida y administración.
- **Registrar entrada**: placa, tipo de vehículo y asignación de celda con su comprobante.
- **Registrar salida**: búsqueda por placa o ticket, cálculo del cobro y confirmación del pago.
- **Administración**: tarifas, política de cobro, celdas e historial de pagos.

## Estructura del proyecto

| Archivo | Contenido |
| --- | --- |
| `principal.py` | Punto de entrada. Crea el parqueadero, carga los datos y abre la ventana. |
| `interfaz.py` | Pantallas de tkinter (panel principal, registro de entrada, salida y cobro, y administración). |
| `parqueadero.py` | Lógica del parqueadero (entradas, salidas, cobros, celdas, tarifas e historial). |
| `modelos.py` | Clases `Vehiculo`, `Automovil`, `Motocicleta`, `Celda` y `Registro`. |
| `estrategias.py` | Políticas de cobro (`EstrategiaCobro` y sus cuatro subclases). |
| `persistencia.py` | Lectura y escritura del archivo `parkcontrol.json`. |

## Documentación

La documentación de diseño del proyecto se encuentra en la raíz del repositorio:

- `Documentacion_Proyecto_Final.pdf`
