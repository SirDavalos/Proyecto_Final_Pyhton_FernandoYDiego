import json
import curses
from UI import UI

class Opcion:
    def __init__(self, id , texto):
        self.id = id
        self.texto = texto

class Dialogos:
    def __init__(self, dialogo, titulo, texto):
        self.dialogo = dialogo
        self.titulo = titulo
        self.texto = texto

class Opciones:
    def __init__(self, dialogo, titulo, texto, pregunta, opciones):
        self.dialogo = dialogo
        self.titulo = titulo
        self.texto = texto
        self.pregunta = pregunta
        self.opciones = opciones

def conseguir_dialogo():
    with open("Historia/SinOpciones.json", "r", encoding="utf-8") as archivo:
        datosDialogos = json.load(archivo)

    with open("Historia/ConOpciones.json", "r", encoding="utf-8") as archivo:
        datosOpciones = json.load(archivo)

    dialogos = {}
    opcion = {}

    for d in datosDialogos:
        dialogos[d["dialogo"]] = Dialogos(d["dialogo"], d["titulo"], d["texto"])

    for d in datosOpciones:
        decisiones = [Opcion(o["id"], o["texto"]) for o in d["opciones"]]
        opcion[d["dialogo"]] = Opciones(d["dialogo"], d["titulo"], d["texto"], d["pregunta"], decisiones)

    return dialogos, opcion

def mostrar_escena(stdscr, clave, dialogos, opciones):
    curses.flushinp()
    stdscr.erase()

    #Si hay opciones
    if clave in opciones:
        e = opciones[clave]
        texto = f"{e.texto}\n{e.pregunta}"
        textos_opciones = [o.texto for o in e.opciones]
        elegido = UI.mostrar_decision(stdscr, e.titulo, texto, textos_opciones)

        if elegido is None:
            return None
        return next(o for o in e.opciones if o.texto == elegido)

    #Si no hay opciones
    if clave in dialogos:
        e = dialogos[clave]
        ancho = stdscr.getmaxyx()[1]
        colores = UI.inicializar_colores()
        cian = colores["CIAN"] if colores else 0

        stdscr.addstr(0, 2, e.titulo[:ancho - 4], cian | curses.A_BOLD)
        fila = UI.mostrar_dialogo(stdscr, e.texto, y=2)
        UI.esperar_tecla(stdscr, fila + 1)
        return None

    #Error en caso de que no encuentre la escena en ninguno de los dos JSON
    raise KeyError(f"La escena {clave} no existe!")

def mostrar_consecuencia(stdscr, eleccion, mensaje):
    stdscr.erase()
    fila = UI.mostrar_dialogo(stdscr, f"Decision tomada: {eleccion.texto}", attr=curses.A_BOLD)
    fila = UI.mostrar_dialogo(stdscr, mensaje, y = fila + 1)
    UI.esperar_tecla(stdscr, fila + 1)

def ejecutar_historia(stdscr):
    lealtad, reputacion, conocimiento, humanidad = 0, 0, 0, 0

    dialogos, opciones = conseguir_dialogo()

    #Clave para enseñar la siguiente escena
    clave_escena = "Capitulo 1 introduccion"

    #NOTA PARA DIEGO:
    #LO DE ABAJO SON EJEMPLOS. EN EL CODIGO FINAL, SE HARA COPIA Y PEGA DE LAS DECISIONES, ASI QUE ESTA PARTE VA A SER LARGA
    #Eleccion 1
    #DIALOGO SIN DECISION
    mostrar_escena(stdscr, clave_escena , dialogos, opciones)

    clave_escena = "Decision 1.1"

    #DIALOGO CON DECISION
    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones )

    if eleccion is None: #Si el usuario sale del menu
        return None

    #COMPROBAR LA DECISION
    stdscr.erase()
    if eleccion.id == "opcA":
        conocimiento += 2
        mostrar_consecuencia(stdscr, eleccion, "Obtienes información sobre su tripulación\n\nConocimiento aumenta en 2")
    else:
        reputacion += 2
        mostrar_consecuencia(stdscr, eleccion, "Elegiste investigar desde el agua\n\nReputación aumenta en 2")

    #Cambiar de escena
    clave_escena = "Decision 1.2"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    #Mostrar la consecuencia
    if eleccion.id == "opcA":
        humanidad += 3
        mostrar_consecuencia(stdscr, eleccion, "Elegiste curarlo y preguntarle qué sucedió\n\nHumanidad aumenta en 3")
    else:
        reputacion += 3
        mostrar_consecuencia(stdscr, eleccion, "Interrogarlo bajo presión\n\nReputación aumenta en 3")