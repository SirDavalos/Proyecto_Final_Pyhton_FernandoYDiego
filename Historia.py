import json
import curses

from prompt_toolkit.formatted_text import fragment_list_to_text

from UI import UI

class Opcion:
    def __init__(self, id , texto, requiere = None):
        self.id = id
        self.texto = texto
        self.requiere = requiere

    def bloqueada(self):
        return self.requiere is not None and not tiene_objeto(self.requiere)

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

#Diccionario para objetos
objetos = {
    "Caja": False,
    "Llave de cobre": False,
    "Documento cifrado": False,
    "Brujula": False,
    "Mapa fragmentado": False,
    "Fragmento del mapa 1": False,
    "Fragmento del mapa 2": False,
    "Daga ceremonial": False,
    "Pólvora especial": False,
    "Carta cifrada": False,
    "Lente de cristal": False,
    "Inscripcion antigua": False,
    "Amuleto de jade": False,
    "Diario de la tripulación": False,
    "Carta de navegacion": False,
    "Amuleto ceremonial": False,
    "Registro del observatorio": False,
    "Corazon de ebano": False,
    "Mapa completo": False
}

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
        #o.get("requiere") devuelve el objeto necesario, o None si la opcion no pide ninguno
        decisiones = [Opcion(o["id"], o["texto"], o.get("requiere")) for o in d["opciones"]]
        opcion[d["dialogo"]] = Opciones(d["dialogo"], d["titulo"], d["texto"], d["pregunta"], decisiones)

    return dialogos, opcion

def mostrar_escena(stdscr, clave, dialogos, opciones):
    curses.flushinp()
    stdscr.erase()

    #Si hay opciones
    if clave in opciones:
        e = opciones[clave]
        texto = f"{e.texto}\n{e.pregunta}"
        etiquetas = []
        bloqueadas = set()
        for i, o in enumerate(e.opciones):
            if o.bloqueada():
                bloqueadas.add(i)
                etiquetas.append(f"[Bloqueado]: requiere {o.requiere}")
            else:
                etiquetas.append(o.texto)

        elegido = UI.mostrar_decision(stdscr, e.titulo, texto, etiquetas, bloqueadas = bloqueadas)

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

def tiene_objeto(nombre):
    if nombre not in objetos:
        raise KeyError(f"El objeto '{nombre}' no existe en el diccionario de objetos")
    return objetos[nombre]

def ejecutar_historia(stdscr):
    lealtad, reputacion, conocimiento, humanidad = 0, 0, 0, 0

    dialogos, opciones = conseguir_dialogo()

    #Clave para enseñar la siguiente escena
    clave_escena = "Capitulo 1"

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
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes información sobre su tripulación\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Elegiste investigar desde el agua\n\nTu reputacion aumenta")

    #Cambiar de escena
    clave_escena = "Decision 1.2"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    #Mostrar la consecuencia
    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Elegiste curarlo y preguntarle qué sucedió\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Interrogarlo bajo presión\n\nTu reputacion aumenta")

    # Cambiar de escena
    clave_escena = "Decision 1.3"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    # Mostrar la consecuencia
    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes documentos comerciales\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Conservas una caja sellada\n\nTu reputacion aumenta")
        objetos["Caja"] = True

    #Cambiar de escena
    clave_escena = "Decision 1.4"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    #Mostrar la consecuencia
    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres una posible conexión templaria.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes monedas y reputación.\n\nTu reputacion aumenta")

    #Cambiar de escena
    clave_escena = "Decision 1.5"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    #Mostrar la consecuencia
    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Un comerciante reconoce tu presencia.\n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres una habitación secreta.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 1.6"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    # Mostrar la consecuencia
    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "El comerciante se convierte en contacto comercial.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres el nombre de un templario.\n\nTu reputacion aumenta")

    clave_escena = "Decision 1.7"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    # Mostrar la consecuencia
    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una pista de navegación.\n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una copia de sus anotaciones.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 1.8"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    # Mostrar la consecuencia
    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes un aliado.\n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, " Descubres una ruta marítima\n\nTu conocimiento aumenta")

    clave_escena = "Decision 1.9"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    # Mostrar la consecuencia
    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Lograste repeler a los atacantes.\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una insignia desconocida\n\nTu reputacion aumenta")

    clave_escena = "Decision 1.10"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    # Mostrar la consecuencia
    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes la insignia templaria.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes dinero\n\nTu reputacion aumenta")

    clave_escena = "Decision 1.11"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    # Mostrar la consecuencia
    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes un contacto\n\nTu lealtad aumenta")

    clave_escena = "Decision 1.12"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    # Mostrar la consecuencia
    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes coordenadas parciales.\n\nTu reputacion aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes su confianza.\n\nTu lealtad aumenta")

    clave_escena = "Decision 1.13"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    # Mostrar la consecuencia
    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Encuentras una entrada oculta.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Encuentras un campamento abandonado.\n\nTu reputacion aumenta")

    clave_escena = "Decision 1.14"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    # Mostrar la consecuencia
    if eleccion.id == "opcA":
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una herramienta oxidada\n\nTu conocimiento aumenta")
    else:
        mostrar_consecuencia(stdscr, eleccion, "Descubres una referencia a una llave.\n\nTu conocimiento aumenta")

    conocimiento += 1

    clave_escena = "Decision 1.15"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    # Mostrar la consecuencia
    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Logras localizar al ladron.\n\nTu reputacion aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Los habitantes te guian hacia el ladron.\n\nTu humanidad aumenta")

    clave_escena = "Decision 1.16"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion is None:
        return None

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes la llave de cobre\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes la llave de cobre\n\nTu reputacion aumenta")

    objetos["Llave de cobre"] = True

    clave_escena = "Decision 1.17"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres una inscripción\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Encuentras otra pista\n\nTu reputacion aumenta")

    clave_escena = "Decision 1.18"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes información histórica.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una pieza antigua\n\nTu reputacion aumenta")

    clave_escena = "Decision 1.19"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "El barco queda reparado.\n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Pierdes la confianza de algunos marineros\n\nTu conocimiento aumenta")

    clave_escena = "Decision 1.20"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes provisiones. \n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes un contacto comercial.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 1.21"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes provisiones. \n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes un contacto comercial.\n\nTu conocimiento aumenta")


    clave_escena = "Decision 1.22"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres la ubicación de un segundo fragmento. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes reconocimiento entre los piratas.\n\nTu reputacion aumenta")


    clave_escena = "Decision 1.22"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres la ubicación de un segundo fragmento. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes reconocimiento entre los piratas.\n\nTu reputacion aumenta")

    clave_escena = "Decision 1.23"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Conservas tu libertad.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu reputacion aumenta")

    clave_escena = "Decision 1.24"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes un documento cifrado.\n\nTu conocimiento aumenta")
        objetos["Documento cifrado"] = True
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes información incompleta\n\nTu reputacion aumenta")

    clave_escena = "Decision 1.25"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una ruta precisa.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una ruta aproximada.\n\nTu reputacion aumenta")

    clave_escena = "Decision 1.26"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Conservas tus ganancias.\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Pierdes dinero\n\nTu reputacion aumenta")

    clave_escena = "Decision 1.27"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Pierdes parte de los documentos\n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Pierdes parte de tu tripulacion y carga\n\nTu conocimiento aumenta")


    clave_escena = "Decision 1.28"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes provisiones.\n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        objetos["Brujula"] = True
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una brújula templaria.\n\nTu conocimiento aumenta")


    clave_escena = "Decision 1.29"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        objetos["Brujula"] = True
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")
    else:
        reputacion += 1
        objetos["Brujula"] = False
        mostrar_consecuencia(stdscr, eleccion, "Obtienes dinero.\n\nTu reputacion aumenta")


    clave_escena = "Decision 1.30"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        objetos["Fragmento del mapa 1"] = True
        mostrar_consecuencia(stdscr, eleccion, "Obtienes el primer fragmento del mapa. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Pierdes recursos y obtienes una pista incompleta.\n\nTu reputacion aumenta")

    clave_escena = "Capitulo 2"

    mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    clave_escena = "Decision 2.31"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "La tripulacion te admira por tu honestidad. \n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Crees que es mejor que menos personas sepan.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 2.32"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Vas a conocer a Barbanegra \n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "No confias en el.\n\nTu conocimiento aumenta")


    clave_escena = "Decision 2.33"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Por ahora seran camaradas \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Logran un acuerdo\n\nTu reputacion aumenta")


    clave_escena = "Decision 2.34"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward decide atacar de una vez. \n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward decide luchar en otro momento.\n\nTu conocimiento aumenta")


    clave_escena = "Decision 2.35"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "El hombre le da las gracias y le dice todo lo que sabe \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres el nombre de un agente \n\nTu reputacion aumenta")

    clave_escena = "Decision 2.36"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Escuchas todo lo que dice el agente. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Lo confrontas directamnte \n\nTu reputacion aumenta")

    clave_escena = "Decision 2.37"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Logras decifrar el mensaje en la cancion. \n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Te dice directamente todo lo que sabe. \n\nTu lealtad aumenta")

    clave_escena = "Decision 2.38"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Decides ir por la cueva. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Al ir a la casa, encuentras un papel que te lleva a la cueva. \n\nTu reputacion aumenta")


    clave_escena = "Decision 2.39"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        objetos["Mapa fragmentado"] = True
        mostrar_consecuencia(stdscr, eleccion, "Consigues el mapa fragmentado. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Arriesgas recursos y obtienes una copia incompleta del mapa. \n\nTu reputacion aumenta")

    clave_escena = "Decision 2.40"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "El aliado promete guardar la copia del mapa. \n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Prefieres no arriesgar que la informacion salga. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 2.41"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "El hombre se salva gracias a ti. \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Los piratas cuelgan al hombre. \n\nTu reputacion aumenta")


    clave_escena = "Decision 2.42"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Le dices lo que contiene el mapa. \n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Rechazas la oferta. Es mejor no arriesgarlo. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 2.43"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Decides ir a la busqueda directamente  . \n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tras consultarlo, se decide que es mejor ir a la busqueda de Kidd. \n\nTu lealtad aumenta")

    clave_escena = "Decision 2.44"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes información sobre una cámara antigua. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, " Descubres un contacto alternativo. \n\nTu reputacion aumenta")

    clave_escena = "Decision 2.45"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Escuchas atentamente a la mujer. \n\nTu humanidad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, " Descubres un contacto alternativo. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 2.46"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes el medallón pirata. \n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes coordenadas. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 2.47"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Los guardias miran a otro lado. \n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Logras encontrar una entrada alterna. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 2.48"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        objetos["Pólvora especial"] = True
        mostrar_consecuencia(stdscr, eleccion, "Obtienes pólvora especial. \n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Logras encontrar una entrada alterna. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 2.49"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Defiendes a los trabajadores, contra todo pronostico. \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Consigues la mercancia. \n\nTu reputacion aumenta")

    clave_escena = "Decision 2.50"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres evidencia incriminatoria contra el tripulante. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Algunos de sus amigos de rogan por conseguir informacion primero. \n\nTu reputacion aumenta")

    clave_escena = "Decision 2.51"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Ahora con evidencia, el tripulante es expulsado definiticamente. \n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Chantajeas al traidor para que te diga todo. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 2.52"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienesla carta cifrada. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una interpretación parcial. \n\nTu reputacion aumenta")

    clave_escena = "Decision 2.53"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Decides buscar cualquier informacion posible. \n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Buscas a personas que puedan tener alguna relacion. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 2.54"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Decides confrontarlo de una vez y consigues las llaves a su residencia. \n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tras un rato, llegas a la residencia del comandante. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 2.55"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Encuentras documentos de interes. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Encuentras documentos dentro de los objetos. \n\nTu reputacion aumenta")

    clave_escena = "Decision 2.56"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        objetos["Lente de cristal"] = True
        mostrar_consecuencia(stdscr, eleccion, "Obtienes la lente de cristal. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una interpretación incompleta. \n\nTu reputacion aumenta")

    clave_escena = "Decision 2.57"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres coordenadas adicionales. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres coordenadas aproximadas. \n\nTu reputacion aumenta")

    clave_escena = "Decision 2.58"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "La tripulacion agradece la reparticion de las ganancias. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "La Jackdaw ahora es mas letal que nunca. \n\nTu reputacion aumenta")

    clave_escena = "Decision 2.59"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Es mejor salir lo mas rapido posible. \n\nTu reputacion aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Los aliados adicionales siempre son bienvenidos. \n\nTu lealtad aumenta")

    clave_escena = "Decision 2.60"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Abres la entrada. \n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Pierdes parte de las provisiones. \n\nTu humanidad aumenta")

    clave_escena = "Capitulo 3"

    mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    clave_escena = "Decision 3.61"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        objetos["Inscripcion antigua"] = True
        mostrar_consecuencia(stdscr, eleccion, "Encuentras una inscripción antigua que menciona a los Precursores. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Encuentras un corredor que parece conducir a una cámara subterránea. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.62"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        objetos["Inscripcion antigua"] = True
        mostrar_consecuencia(stdscr, eleccion, "La tripulación gana confianza en Edward. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue adelantarse, aunque algunos marineros comienzan a desconfiar de sus decisiones. \n\nTu reputacion aumenta")


