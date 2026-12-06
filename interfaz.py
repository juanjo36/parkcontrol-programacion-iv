"""Interfaz gráfica de ParkControl con tkinter."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from estrategias import (TarifaPorMinutos, TarifaPlana, TarifaNocturna,
                         TarifaConvenio)

# ----------
# | Estilo |
# ----------

COLOR_FONDO = "#F2F5FA"
COLOR_PRIMARIO = "#1B2A49"
COLOR_PRIMARIO_CLARO = "#2B4170"
COLOR_ACENTO = "#2A9D8F"
COLOR_ACENTO_OSCURO = "#21867A"
COLOR_TARJETA = "#FFFFFF"
COLOR_BORDE = "#D9DFEA"
COLOR_TEXTO = "#1F2937"
COLOR_TEXTO_SUAVE = "#6B7280"
COLOR_LIBRE = "#2FA566"
COLOR_OCUPADA = "#D64545"
COLOR_INACTIVA = "#9AA3B2"
COLOR_AVISO = "#E9A23B"

FUENTE = "Segoe UI"
F_TITULO = (FUENTE, 20, "bold")
F_SUBTITULO = (FUENTE, 13, "bold")
F_NORMAL = (FUENTE, 11)
F_PEQUENA = (FUENTE, 9)
F_NUMERO = (FUENTE, 24, "bold")
F_BOTON = (FUENTE, 11, "bold")

POLITICAS = [
    ("Por minutos", TarifaPorMinutos),
    ("Plana", TarifaPlana),
    ("Nocturna", TarifaNocturna),
    ("Convenio", TarifaConvenio),
]

NOMBRE_ZONA = {"A": "Zona A - Automóviles", "M": "Zona M - Motocicletas"}
TIPOS = [("Automovil", "Automóvil"), ("Motocicleta", "Motocicleta")]

# --------------
# | Utilidades |
# --------------


def formato_pesos(valor):
    return "$ " + f"{int(valor):,}".replace(",", ".")


def formato_fecha(valor):
    if isinstance(valor, datetime):
        return valor.strftime("%Y-%m-%d %H:%M")
    return str(valor)


def desempaquetar(resultado):  # Respuesta de los metodos del parqueadero
    if isinstance(resultado, tuple) and len(resultado) == 2:
        return resultado
    if resultado is None or resultado is False:
        return False, "No se pudo completar la operación."
    return True, resultado


def id_de_celda(valor):
    if hasattr(valor, "get_id"):
        return valor.get_id()
    return valor


class Boton(tk.Button):
    """Botón personalizado con efecto de resaltado al pasar el mouse."""

    def __init__(self, master, texto, comando, color=COLOR_ACENTO,
                 hover=COLOR_ACENTO_OSCURO, **kwargs):
        super().__init__(
            master, text=texto, command=comando, bg=color, fg="white",
            activebackground=hover, activeforeground="white", font=F_BOTON,
            relief="flat", bd=0, cursor="hand2", padx=18, pady=9, **kwargs)
        self._color = color
        self._hover = hover
        self.bind("<Enter>", self._evento_entrar)
        self.bind("<Leave>", self._evento_salir)

    def _evento_entrar(self, evento):
        self._al_entrar()

    def _evento_salir(self, evento):
        self._al_salir()

    def _al_entrar(self):
        if str(self["state"]) != "disabled":
            self.config(bg=self._hover)

    def _al_salir(self):
        if str(self["state"]) != "disabled":
            self.config(bg=self._color)

    def habilitar(self, activo):
        if activo:
            self.config(state="normal", bg=self._color, cursor="hand2")
        else:
            self.config(state="disabled", bg=COLOR_INACTIVA, cursor="arrow")


def tarjeta(master, **kwargs):
    return tk.Frame(
        master, bg=COLOR_TARJETA, highlightthickness=1,
        highlightbackground=COLOR_BORDE, **kwargs)


# -----------------
# | Pantalla base |
# -----------------

class PantallaBase(tk.Frame):
    """Barra superior y utilidades comunes para todas las pantallas."""

    def __init__(self, master, app, parqueadero, titulo):
        super().__init__(master, bg=COLOR_FONDO)
        self.app = app
        self.parqueadero = parqueadero
        self.titulo = titulo
        self._construir_barra()
        self.cuerpo = tk.Frame(self, bg=COLOR_FONDO)
        self.cuerpo.pack(fill="both", expand=True, padx=28, pady=20)
        self.construir()

    def _construir_barra(self):
        barra = tk.Frame(self, bg=COLOR_PRIMARIO, height=60)
        barra.pack(fill="x")
        barra.pack_propagate(False)

        marca = tk.Frame(barra, bg=COLOR_PRIMARIO)
        marca.pack(side="left", padx=24)
        tk.Label(
            marca, text="P", bg=COLOR_ACENTO, fg="white",
            font=(FUENTE, 15, "bold"), width=2).pack(side="left")
        tk.Label(
            marca, text="  ParkControl", bg=COLOR_PRIMARIO, fg="white",
            font=(FUENTE, 16, "bold")).pack(side="left")

        derecha = tk.Frame(barra, bg=COLOR_PRIMARIO)
        derecha.pack(side="right", padx=20)
        Boton(
            derecha, "Inicio", self.ir_inicio,
            color=COLOR_PRIMARIO_CLARO, hover=COLOR_ACENTO,
        ).pack(side="left", padx=4, pady=10)
        Boton(
            derecha, "Admin", self.ir_admin,
            color=COLOR_PRIMARIO_CLARO, hover=COLOR_ACENTO,
        ).pack(side="left", padx=4, pady=10)

    def ir_inicio(self):
        self.app.mostrar("principal")

    def ir_admin(self):
        self.app.mostrar("admin")

    def encabezado(self, texto, subtitulo=""):
        tk.Label(
            self.cuerpo, text=texto, bg=COLOR_FONDO,
            fg=COLOR_PRIMARIO, font=F_TITULO).pack(anchor="w")
        if subtitulo:
            tk.Label(
                self.cuerpo, text=subtitulo, bg=COLOR_FONDO,
                fg=COLOR_TEXTO_SUAVE, font=F_NORMAL).pack(anchor="w")

    def etiqueta_mensaje(self, master):
        lbl = tk.Label(
            master, text="", bg=master["bg"], font=F_NORMAL,
            wraplength=520, justify="left", anchor="w")
        return lbl

    def mostrar_mensaje(self, etiqueta, texto, ok=False):
        if ok:
            color = COLOR_LIBRE
        else:
            color = COLOR_OCUPADA
        etiqueta.config(text=texto, fg=color)

    def construir(self):
        raise NotImplementedError

    def actualizar(self):
        raise NotImplementedError


# -------------------
# | Panel principal |
# -------------------

class PantallaPrincipal(PantallaBase):
    """Panel principal con resumen de ocupación, ingresos y accesos."""

    def __init__(self, master, app, parqueadero):
        super().__init__(master, app, parqueadero, "Panel principal")

    def construir(self):
        self.encabezado(
            "Panel principal", "Estado del parqueadero en tiempo real")

        # Tarjetas de resumen
        resumen = tk.Frame(self.cuerpo, bg=COLOR_FONDO)
        resumen.pack(fill="x", pady=(16, 8))
        self.lbl_libres = self._tarjeta_dato(
            resumen, "Celdas libres", COLOR_LIBRE)
        self.lbl_ocupadas = self._tarjeta_dato(
            resumen, "Celdas ocupadas", COLOR_OCUPADA)
        self.lbl_ingresos = self._tarjeta_dato(
            resumen, "Ingresos del día", COLOR_ACENTO)

        # Mapa de celdas
        caja = tarjeta(self.cuerpo)
        caja.pack(fill="both", expand=True, pady=8)
        tk.Label(
            caja, text="Ocupación por zona", bg=COLOR_TARJETA,
            fg=COLOR_PRIMARIO, font=F_SUBTITULO).pack(
                anchor="w", padx=18, pady=(14, 0))
        self.zona_celdas = tk.Frame(caja, bg=COLOR_TARJETA)
        self.zona_celdas.pack(fill="both", expand=True, padx=18, pady=10)

        leyenda = tk.Frame(caja, bg=COLOR_TARJETA)
        leyenda.pack(anchor="w", padx=18, pady=(0, 12))
        estados = (
            (COLOR_LIBRE, "Libre"),
            (COLOR_OCUPADA, "Ocupada"),
            (COLOR_INACTIVA, "Desactivada"),
        )
        for color, texto in estados:
            tk.Label(leyenda, bg=color, width=2).pack(side="left")
            tk.Label(
                leyenda, text=" " + texto + "    ", bg=COLOR_TARJETA,
                fg=COLOR_TEXTO_SUAVE, font=F_PEQUENA).pack(side="left")

        # Accesos
        botones = tk.Frame(self.cuerpo, bg=COLOR_FONDO)
        botones.pack(pady=(8, 0))
        Boton(
            botones, "Registrar entrada", self.ir_entrada,
        ).pack(side="left", padx=8)
        Boton(
            botones, "Registrar salida", self.ir_salida,
            color=COLOR_PRIMARIO_CLARO, hover=COLOR_PRIMARIO,
        ).pack(side="left", padx=8)

    def ir_entrada(self):
        self.app.mostrar("entrada")

    def ir_salida(self):
        self.app.mostrar("salida")

    def _tarjeta_dato(self, master, titulo, color):
        t = tarjeta(master)
        t.pack(side="left", expand=True, fill="x", padx=6)
        tk.Frame(t, bg=color, height=4).pack(fill="x")
        tk.Label(
            t, text=titulo, bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE,
            font=F_NORMAL).pack(anchor="w", padx=16, pady=(10, 0))
        valor = tk.Label(
            t, text="-", bg=COLOR_TARJETA, fg=color, font=F_NUMERO)
        valor.pack(anchor="w", padx=16, pady=(0, 10))
        return valor

    def actualizar(self):
        celdas = self.parqueadero.get_celdas()
        libres = 0
        ocupadas = 0
        for c in celdas:
            if c.esta_libre():
                libres += 1
            elif c.get_activa() and c.get_placa_ocupante() != "":
                ocupadas += 1
        self.lbl_libres.config(text=str(libres))
        self.lbl_ocupadas.config(text=str(ocupadas))
        self.lbl_ingresos.config(
            text=formato_pesos(self.parqueadero.ingresos_del_dia()))

        for w in self.zona_celdas.winfo_children():
            w.destroy()

        zonas = ["A", "M"]
        for fila, zona in enumerate(zonas):
            tk.Label(
                self.zona_celdas,
                text=NOMBRE_ZONA.get(zona, "Zona " + zona),
                bg=COLOR_TARJETA, fg=COLOR_TEXTO,
                font=(FUENTE, 11, "bold"),
            ).grid(row=fila * 2, column=0, sticky="w", pady=(8, 4))
            marco = tk.Frame(self.zona_celdas, bg=COLOR_TARJETA)
            marco.grid(row=fila * 2 + 1, column=0, sticky="w")
            propias = []
            for c in celdas:
                if c.get_zona() == zona:
                    propias.append(c)
            for i, c in enumerate(propias):
                self._dibujar_celda(marco, c, i // 10, i % 10)

    def _dibujar_celda(self, master, celda, fila, columna):
        if not celda.get_activa():
            color = COLOR_INACTIVA
            texto = "{}\n---".format(celda.get_id())
        elif celda.get_placa_ocupante() != "":
            color = COLOR_OCUPADA
            texto = "{}\n{}".format(
                celda.get_id(), celda.get_placa_ocupante())
        else:
            color = COLOR_LIBRE
            texto = "{}\nlibre".format(celda.get_id())
        tk.Label(
            master, text=texto, bg=color, fg="white",
            font=(FUENTE, 10, "bold"), width=8, height=3,
        ).grid(row=fila, column=columna, padx=4, pady=4)


# ---------------------------
# | 9.2 Registro de entrada |
# ---------------------------

class PantallaEntrada(PantallaBase):
    """Pantalla para registrar el ingreso de vehículos y mostrar el comprobante."""

    def __init__(self, master, app, parqueadero):
        super().__init__(master, app, parqueadero, "Registrar entrada")

    def construir(self):
        self.encabezado(
            "Registrar entrada", "Ingrese la placa y el tipo de vehículo")

        form = tarjeta(self.cuerpo)
        form.pack(fill="x", pady=16)
        interior = tk.Frame(form, bg=COLOR_TARJETA)
        interior.pack(fill="x", padx=24, pady=20)

        tk.Label(
            interior, text="Placa", bg=COLOR_TARJETA, fg=COLOR_TEXTO,
            font=F_NORMAL).grid(row=0, column=0, sticky="w", pady=6)
        self.var_placa = tk.StringVar()
        self.entry_placa = tk.Entry(
            interior, textvariable=self.var_placa, font=(FUENTE, 14),
            width=14, relief="solid", bd=1)
        self.entry_placa.grid(row=0, column=1, sticky="w", padx=14, pady=6)
        self.entry_placa.bind("<Return>", self.al_presionar_enter)

        tk.Label(
            interior, text="Tipo", bg=COLOR_TARJETA, fg=COLOR_TEXTO,
            font=F_NORMAL).grid(row=1, column=0, sticky="w", pady=6)
        self.var_tipo = tk.StringVar(value="Automovil")
        radios = tk.Frame(interior, bg=COLOR_TARJETA)
        radios.grid(row=1, column=1, sticky="w", padx=14)
        for valor, texto in TIPOS:
            tk.Radiobutton(
                radios, text=texto, value=valor, variable=self.var_tipo,
                bg=COLOR_TARJETA, activebackground=COLOR_TARJETA,
                selectcolor=COLOR_TARJETA, font=F_NORMAL,
                cursor="hand2").pack(side="left", padx=(0, 18))

        Boton(interior, "Asignar celda", self.asignar).grid(
            row=2, column=1, sticky="w", padx=14, pady=(14, 0))

        self.lbl_mensaje = self.etiqueta_mensaje(interior)
        self.lbl_mensaje.grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(10, 0))

        # Comprobante
        self.comprobante = tarjeta(self.cuerpo)
        self.comprobante.pack(fill="x")
        tk.Frame(self.comprobante, bg=COLOR_ACENTO, height=4).pack(fill="x")
        tk.Label(
            self.comprobante, text="COMPROBANTE DE INGRESO",
            bg=COLOR_TARJETA, fg=COLOR_ACENTO,
            font=F_SUBTITULO).pack(anchor="w", padx=24, pady=(12, 4))
        self.lbl_ticket = tk.Label(
            self.comprobante,
            text="Aún no se ha registrado ninguna entrada.",
            bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE, font=F_NORMAL,
            justify="left", anchor="w")
        self.lbl_ticket.pack(anchor="w", padx=24, pady=(0, 16))

    def al_presionar_enter(self, evento):
        self.asignar()

    def asignar(self):
        placa = self.var_placa.get().strip()
        if placa == "":
            self.mostrar_mensaje(
                self.lbl_mensaje, "La placa no puede estar vacía.")
            return
        if " " in placa:
            self.mostrar_mensaje(
                self.lbl_mensaje, "La placa no puede contener espacios.")
            return

        ok, dato = desempaquetar(
            self.parqueadero.registrar_entrada(
                placa.upper(), self.var_tipo.get()))
        if not ok:
            self.mostrar_mensaje(self.lbl_mensaje, str(dato))
            return

        self.parqueadero.guardar()
        id_celda = id_de_celda(dato.get_celda())
        zona = self._zona_de(id_celda)
        self.lbl_ticket.config(
            fg=COLOR_TEXTO,
            text=("Ticket N.° {}\nPlaca: {}\nCelda: {} (zona {})\n"
                  "Hora de entrada: {}").format(
                      dato.get_numero_ticket(), dato.get_placa(), id_celda,
                      zona, formato_fecha(dato.get_hora_entrada())))
        self.mostrar_mensaje(self.lbl_mensaje, "Entrada registrada.", True)
        self.var_placa.set("")
        self.entry_placa.focus_set()

    def _zona_de(self, id_celda):
        for c in self.parqueadero.get_celdas():
            if c.get_id() == id_celda:
                return c.get_zona()
        return "?"

    def actualizar(self):
        self.var_placa.set("")
        self.mostrar_mensaje(self.lbl_mensaje, "")
        self.entry_placa.focus_set()


# -------------------------------------
# | 9.3 Salida y liquidacion de cobro |
# -------------------------------------

class PantallaSalida(PantallaBase):
    """Pantalla para buscar vehículos activos, liquidar y confirmar el pago."""

    def __init__(self, master, app, parqueadero):
        self._registro = None
        super().__init__(master, app, parqueadero, "Salida y cobro")

    def construir(self):
        self.encabezado(
            "Salida y cobro",
            "Busque el vehículo por placa o número de ticket")

        busqueda = tarjeta(self.cuerpo)
        busqueda.pack(fill="x", pady=16)
        interior = tk.Frame(busqueda, bg=COLOR_TARJETA)
        interior.pack(fill="x", padx=24, pady=18)
        self.var_busqueda = tk.StringVar()
        self.entry_busqueda = tk.Entry(
            interior, textvariable=self.var_busqueda, font=(FUENTE, 14),
            width=18, relief="solid", bd=1)
        self.entry_busqueda.pack(side="left")
        self.entry_busqueda.bind("<Return>", self.al_presionar_enter)
        Boton(interior, "Buscar", self.buscar).pack(side="left", padx=12)
        self.lbl_mensaje = self.etiqueta_mensaje(busqueda)
        self.lbl_mensaje.pack(anchor="w", padx=24, pady=(0, 12))

        # Liquidacion
        self.liquidacion = tarjeta(self.cuerpo)
        self.liquidacion.pack(fill="x")
        tk.Frame(self.liquidacion, bg=COLOR_PRIMARIO, height=4).pack(fill="x")
        tk.Label(
            self.liquidacion, text="LIQUIDACIÓN", bg=COLOR_TARJETA,
            fg=COLOR_PRIMARIO, font=F_SUBTITULO).pack(
                anchor="w", padx=24, pady=(12, 4))
        self.lbl_detalle = tk.Label(
            self.liquidacion,
            text="Busque un vehículo para ver el cobro.",
            bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE, font=F_NORMAL,
            justify="left", anchor="w")
        self.lbl_detalle.pack(anchor="w", padx=24)
        self.lbl_valor = tk.Label(
            self.liquidacion, text="", bg=COLOR_TARJETA, fg=COLOR_ACENTO,
            font=(FUENTE, 28, "bold"))
        self.lbl_valor.pack(anchor="w", padx=24, pady=(6, 4))
        self.btn_pagar = Boton(
            self.liquidacion, "Confirmar pago", self.confirmar)
        self.btn_pagar.pack(anchor="w", padx=24, pady=(4, 18))
        self.btn_pagar.habilitar(False)

    def al_presionar_enter(self, evento):
        self.buscar()

    def buscar(self):
        texto = self.var_busqueda.get().strip()
        self._limpiar_liquidacion()
        if texto == "":
            self.mostrar_mensaje(
                self.lbl_mensaje,
                "Escriba una placa o un número de ticket.")
            return
        registro = self.parqueadero.buscar_activo(texto.upper())
        if registro is None:
            self.mostrar_mensaje(
                self.lbl_mensaje, "Vehículo no encontrado.")
            return

        minutos, monto = self.parqueadero.calcular_cobro(registro)
        self._registro = registro
        politica = self.parqueadero.get_politica().nombre()
        detalle = ("Ticket N.° {}   |   Placa: {}\nCelda: {}\n"
                   "Entrada: {}\nTiempo: {} min   |   Política: {}").format(
                       registro.get_numero_ticket(),
                       registro.get_placa(),
                       id_de_celda(registro.get_celda()),
                       formato_fecha(registro.get_hora_entrada()),
                       minutos,
                       politica)
        self.lbl_detalle.config(fg=COLOR_TEXTO, text=detalle)
        self.lbl_valor.config(text=formato_pesos(monto))
        self.btn_pagar.habilitar(True)
        self.mostrar_mensaje(self.lbl_mensaje, "Vehículo encontrado.", True)

    def confirmar(self):
        if self._registro is None:
            return
        ok, dato = desempaquetar(
            self.parqueadero.registrar_salida(self._registro))
        if not ok:
            self.mostrar_mensaje(self.lbl_mensaje, str(dato))
            return
        self.parqueadero.guardar()
        mensaje_pago = ("Placa {}\nValor cobrado: {}\n\n"
                        "La celda quedó libre.").format(
                            dato.get_placa(), formato_pesos(dato.get_monto()))
        messagebox.showinfo("Pago confirmado", mensaje_pago)
        self.var_busqueda.set("")
        self._limpiar_liquidacion()
        self.mostrar_mensaje(self.lbl_mensaje, "Pago registrado.", True)

    def _limpiar_liquidacion(self):
        self._registro = None
        self.lbl_detalle.config(
            text="Busque un vehículo para ver el cobro.",
            fg=COLOR_TEXTO_SUAVE)
        self.lbl_valor.config(text="")
        self.btn_pagar.habilitar(False)
        self.mostrar_mensaje(self.lbl_mensaje, "")

    def actualizar(self):
        self.var_busqueda.set("")
        self._limpiar_liquidacion()
        self.entry_busqueda.focus_set()


# ----------------------
# | 9.4 Administracion |
# ----------------------

class PantallaAdmin(PantallaBase):
    """Pantalla de administración de tarifas, política de cobro, celdas e historial."""

    def __init__(self, master, app, parqueadero):
        super().__init__(master, app, parqueadero, "Administración")

    def construir(self):
        self.encabezado(
            "Administración",
            "Tarifas, política de cobro, celdas e historial")

        columnas = tk.Frame(self.cuerpo, bg=COLOR_FONDO)
        columnas.pack(fill="both", expand=True, pady=(12, 0))
        izq = tk.Frame(columnas, bg=COLOR_FONDO)
        izq.pack(side="left", fill="y", padx=(0, 10))
        der = tk.Frame(columnas, bg=COLOR_FONDO)
        der.pack(side="left", fill="both", expand=True, padx=(10, 0))

        self._seccion_tarifas(izq)
        self._seccion_politica(izq)
        self._seccion_celdas(izq)
        self._seccion_historial(der)

        pie = tk.Frame(self.cuerpo, bg=COLOR_FONDO)
        pie.pack(fill="x", pady=(10, 0))
        self.lbl_mensaje = self.etiqueta_mensaje(pie)
        self.lbl_mensaje.pack(side="left")
        Boton(pie, "Guardar cambios", self.guardar_cambios).pack(side="right")

    # --- secciones -------------------------------------------------------
    def _seccion(self, master, titulo):
        t = tarjeta(master)
        t.pack(fill="x", pady=6)
        tk.Label(
            t, text=titulo, bg=COLOR_TARJETA, fg=COLOR_PRIMARIO,
            font=F_SUBTITULO).pack(anchor="w", padx=16, pady=(10, 4))
        interior = tk.Frame(t, bg=COLOR_TARJETA)
        interior.pack(fill="x", padx=16, pady=(0, 12))
        return interior

    def _seccion_tarifas(self, master):
        s = self._seccion(master, "Tarifa base por hora")
        self.var_tarifas = {}
        for fila, (tipo, texto) in enumerate(TIPOS):
            tk.Label(
                s, text=texto, bg=COLOR_TARJETA, font=F_NORMAL,
                width=12, anchor="w").grid(row=fila, column=0, pady=3)
            var = tk.StringVar()
            self.var_tarifas[tipo] = var
            tk.Entry(
                s, textvariable=var, font=F_NORMAL, width=10,
                relief="solid", bd=1).grid(row=fila, column=1, pady=3)

    def _seccion_politica(self, master):
        s = self._seccion(master, "Política de cobro activa")
        self.var_politica = tk.StringVar()
        for i, (texto, _clase) in enumerate(POLITICAS):
            tk.Radiobutton(
                s, text=texto, value=texto, variable=self.var_politica,
                bg=COLOR_TARJETA, activebackground=COLOR_TARJETA,
                selectcolor=COLOR_TARJETA, font=F_NORMAL,
                cursor="hand2").grid(
                    row=i // 2, column=i % 2, sticky="w", padx=(0, 16))

    def _seccion_celdas(self, master):
        s = self._seccion(master, "Celdas")
        tk.Label(
            s, text="Zona", bg=COLOR_TARJETA,
            font=F_NORMAL).grid(row=0, column=0, sticky="w", pady=3)
        self.var_zona = tk.StringVar(value="A")
        ttk.Combobox(
            s, textvariable=self.var_zona, values=["A", "M"],
            width=5, state="readonly").grid(row=0, column=1, padx=8)
        Boton(s, "Agregar", self.agregar_celda).grid(row=0, column=2)

        tk.Label(
            s, text="N.° de celda", bg=COLOR_TARJETA,
            font=F_NORMAL).grid(row=1, column=0, sticky="w", pady=(10, 3))
        self.var_celda = tk.StringVar()
        tk.Entry(
            s, textvariable=self.var_celda, font=F_NORMAL, width=7,
            relief="solid", bd=1).grid(row=1, column=1, padx=8, pady=(10, 3))
        Boton(
            s, "Desactivar", self.desactivar_celda,
            color=COLOR_OCUPADA, hover="#B93636",
        ).grid(row=1, column=2, pady=(10, 3))

    def _seccion_historial(self, master):
        t = tarjeta(master)
        t.pack(fill="both", expand=True, pady=6)
        tk.Label(
            t, text="Historial de pagos", bg=COLOR_TARJETA,
            fg=COLOR_PRIMARIO, font=F_SUBTITULO).pack(
                anchor="w", padx=16, pady=(10, 4))
        estilo = ttk.Style()
        estilo.configure("Treeview", font=F_PEQUENA, rowheight=24)
        estilo.configure("Treeview.Heading", font=(FUENTE, 9, "bold"))
        cols = ("ticket", "placa", "tipo", "salida", "monto")
        self.tabla = ttk.Treeview(t, columns=cols, show="headings", height=12)
        columnas = (
            ("ticket", "Ticket", 55),
            ("placa", "Placa", 80),
            ("tipo", "Tipo", 90),
            ("salida", "Salida", 130),
            ("monto", "Monto", 90),
        )
        for col, texto, ancho in columnas:
            self.tabla.heading(col, text=texto)
            self.tabla.column(col, width=ancho, anchor="center")
        barra = ttk.Scrollbar(t, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y", padx=(0, 8), pady=(0, 12))
        self.tabla.pack(fill="both", expand=True, padx=(16, 0), pady=(0, 12))

    # --- acciones --------------------------------------------------------
    def _entero_positivo(self, texto):
        texto = texto.strip()
        if texto.isdigit() and int(texto) > 0:
            return int(texto)
        return None

    def guardar_cambios(self):
        # Se validan todas las tarifas antes de cambiar algo.
        nuevas = {}
        for tipo, var in self.var_tarifas.items():
            valor = self._entero_positivo(var.get())
            if valor is None:
                self.mostrar_mensaje(
                    self.lbl_mensaje,
                    "La tarifa de {} debe ser un entero mayor que cero.".format(
                        tipo))
                return
            nuevas[tipo] = valor

        for tipo, valor in nuevas.items():
            ok, dato = desempaquetar(
                self.parqueadero.editar_tarifa(tipo, valor))
            if not ok:
                self.mostrar_mensaje(self.lbl_mensaje, str(dato))
                return

        for texto, clase in POLITICAS:
            if texto == self.var_politica.get():
                self.parqueadero.cambiar_politica(clase())
                break

        self.parqueadero.guardar()
        self.mostrar_mensaje(self.lbl_mensaje, "Cambios guardados.", True)

    def agregar_celda(self):
        ok, dato = desempaquetar(
            self.parqueadero.agregar_celda(self.var_zona.get()))
        if ok:
            self.mostrar_mensaje(
                self.lbl_mensaje,
                "Celda {} agregada a la zona {}.".format(
                    dato.get_id(), dato.get_zona()),
                True)
        else:
            self.mostrar_mensaje(self.lbl_mensaje, str(dato))

    def desactivar_celda(self):
        numero = self._entero_positivo(self.var_celda.get())
        if numero is None:
            self.mostrar_mensaje(
                self.lbl_mensaje,
                "El número de celda debe ser un entero mayor que cero.")
            return
        ok, dato = desempaquetar(self.parqueadero.desactivar_celda(numero))
        if ok:
            self.var_celda.set("")
            self.mostrar_mensaje(
                self.lbl_mensaje,
                "Celda {} desactivada.".format(numero), True)
        else:
            self.mostrar_mensaje(self.lbl_mensaje, str(dato))

    def actualizar(self):
        tarifas = self.parqueadero.get_tarifas()
        for tipo, var in self.var_tarifas.items():
            var.set(str(tarifas.get(tipo, "")))

        actual = self.parqueadero.get_politica().nombre()
        for texto, clase in POLITICAS:
            if clase().nombre() == actual:
                self.var_politica.set(texto)

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for r in self.parqueadero.get_historial():
            self.tabla.insert("", "end", values=(
                r.get_numero_ticket(), r.get_placa(), r.get_tipo(),
                formato_fecha(r.get_hora_salida()),
                formato_pesos(r.get_monto())))
        self.mostrar_mensaje(self.lbl_mensaje, "")


# --------------------------------------
# | Ventana principal de la aplicacion |
# --------------------------------------
class Aplicacion(tk.Tk):
    """Contiene las cuatro pantallas y permite cambiar entre ellas."""

    def __init__(self, parqueadero):
        super().__init__()
        self.parqueadero = parqueadero
        self.title("ParkControl - Gestión de parqueadero")
        self.geometry("1000x720")
        self.minsize(900, 660)
        self.configure(bg=COLOR_FONDO)

        contenedor = tk.Frame(self, bg=COLOR_FONDO)
        contenedor.pack(fill="both", expand=True)
        contenedor.grid_rowconfigure(0, weight=1)
        contenedor.grid_columnconfigure(0, weight=1)

        self.pantallas = {}
        clases = {
            "principal": PantallaPrincipal,
            "entrada": PantallaEntrada,
            "salida": PantallaSalida,
            "admin": PantallaAdmin,
        }
        for nombre, clase in clases.items():
            pantalla = clase(contenedor, self, parqueadero)
            pantalla.grid(row=0, column=0, sticky="nsew")
            self.pantallas[nombre] = pantalla

        self.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.mostrar("principal")

    def mostrar(self, nombre):
        pantalla = self.pantallas[nombre]
        pantalla.actualizar()
        pantalla.tkraise()

    def cerrar(self):
        self.parqueadero.guardar()
        self.destroy()
