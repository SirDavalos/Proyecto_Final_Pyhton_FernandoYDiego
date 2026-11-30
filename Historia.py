import json
import curses

from prompt_toolkit.formatted_text import fragment_list_to_text

from UI import UI

class Opcion:
    def __init__(self, id , texto, requiere = None, atributo = None):
        self.id = id
        self.texto = texto
        self.requiere = requiere
        self.atributo = atributo #Decision final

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

def evaluar_final(lista_opciones, atributos):
    for o in lista_opciones:
        if o.atributo not in atributos:
            raise KeyError(f"La opcion '{o.id}' tiene el atributo {o.atributo!r}, que no existe en {list(atributos)}")

    mejor = max(atributos[o.atributo] for o in lista_opciones)
    return [o for o in lista_opciones if atributos[o.atributo] == mejor]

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
        decisiones = [Opcion(o["id"], o["texto"], o.get("requiere"), o.get("atributo")) for o in d["opciones"]]
        opcion[d["dialogo"]] = Opciones(d["dialogo"], d["titulo"], d["texto"], d["pregunta"], decisiones)

    return dialogos, opcion

def mostrar_escena(stdscr, clave, dialogos, opciones, atributos = None):
    curses.flushinp()
    stdscr.erase()

    # Si hay opciones
    if clave in opciones:
        e = opciones[clave]

        # Para la escena final
        lista_final = e.opciones
        if atributos is not None:
            lista_final = evaluar_final(lista_final, atributos)

        texto = f"{e.texto}\n{e.pregunta}"
        etiquetas = []
        bloqueadas = set()
        for i, o in enumerate(lista_final):
            if o.bloqueada():
                bloqueadas.add(i)
                etiquetas.append(f"[Bloqueado]: requiere {o.requiere}")
            else:
                etiquetas.append(o.texto)

        elegido = UI.mostrar_decision(stdscr, e.titulo, texto, etiquetas, bloqueadas = bloqueadas)

        if elegido is None:
            return None
        return next(o for o in lista_final if o.texto == elegido)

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
        objetos["Carta cifrada"] = True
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
        mostrar_consecuencia(stdscr, eleccion, "La tripulación gana confianza en Edward. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue adelantarse, aunque algunos marineros comienzan a desconfiar de sus decisiones. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.63"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre que representan tres etapas de la historia de los Precursores. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward encuentra unas piezas móviles que podrían abrir una puerta secreta. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.64"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue activar el dispositivo sin dañar las ruinas.  \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue mover parte del mecanismo, aunque provoca daños en la estructura. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.65"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward encuentra referencias a un artefacto conocido como el Corazón de Ébano. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward encuentra monedas antiguas y joyas que podrían financiar futuras expediciones.\n\nTu reputacion aumenta")


    clave_escena = "Decision 3.66"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre que el hombre pertenece a una expedición que lleva años atrapada en las ruinas. \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, " Edward consigue superar el obstáculo, aunque algunos miembros de la tripulación resultan heridos. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.67"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward demuestra que la vida de sus hombres está por encima del tesoro. \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward evita detener toda la expedición, aunque algunos marineros consideran que está siendo demasiado ambicioso. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.68"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        objetos["Amuleto de jade"] = True
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene el amuleto de jade, que podría servir para activar antiguos mecanismos. \n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward conserva información sobre el objeto sin alterar las ruinas. \n\nTu humanidad aumenta")

    clave_escena = "Decision 3.69"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        objetos["Amuleto de jade"] = True
        mostrar_consecuencia(stdscr, eleccion, "El mecanismo reconoce el objeto y abre el acceso a la siguiente cámara. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Uno de sus hombres lo abre. \n\nTu reputacion aumenta")


    clave_escena = "Decision 3.70"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        objetos["Fragmento del mapa 2"] = True
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene el segundo fragmento del mapa, aunque desconoce si retirarlo podría activar algún mecanismo de seguridad. \n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Uno de sus hombres lo abre. \n\nTu humanidad aumenta")

    clave_escena = "Decision 3.71"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, " Edward descubre una habitación secreta que contiene documentos antiguos. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, " Edward encuentra un túnel de escape que podría servir para futuras expediciones. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.72"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre que el artefacto está relacionado con una antigua tecnología de los Precursores. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene documentos valiosos, pero pierde parte de la historia del artefacto. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.73"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward comprende que el Corazón podría cambiar el equilibrio de poder en todo el Caribe. \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward considera que los peligros son secundarios frente a la posibilidad de obtener un poder extraordinario. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.74"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        objetos["Diario de la tripulación"] = True
        mostrar_consecuencia(stdscr, eleccion, "Edward encuentra un diario de la tripulación que contiene información sobre las ruinas. \n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre que los exploradores fueron sorprendidos por un antiguo sistema de defensa \n\nTu humanidad aumenta")

    clave_escena = "Decision 3.75"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue atravesar el corredor evitando las trampas. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue encontrar el camino, pero pierde parte de sus provisiones durante el recorrido \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.76"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward fortalece la confianza de sus hombres y demuestra que no pretende quedarse con todas las riquezas. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward conserva los recursos necesarios para continuar la búsqueda, aunque algunos marineros se sienten decepcionados. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.77"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward evita iniciar un enfrentamiento y obtiene la oportunidad de hablar con su capitán. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward se anticipa a un posible ataque, aunque aumenta la tensión entre ambas embarcaciones. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.78"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue una posible conexión con antiguos agentes templarios. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward evita confiar en un enemigo, aunque pierde la oportunidad de obtener información de primera mano. \n\nTu reputacion aumenta")


    clave_escena = "Decision 3.79"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue establecer una relación temporal con un antiguo agente templario. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene información sobre las operaciones enemigas, pero el capitán se convierte en un adversario. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.80"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue organizar mejor a su tripulación. \n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, " Edward mantiene la ventaja sobre sus enemigos, aunque la tripulación comienza a mostrar signos de agotamiento. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 3.81"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        objetos["Mapa completo"] = True
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene el mapa completo y descubre las coordenadas exactas. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue un mapa aproximado, aunque debe gastar parte de sus ganancias\n\nTu reputacion aumenta")

    clave_escena = "Decision 3.82"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward establece una ruta precisa hacia el destino. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward encuentra una posible ruta, aunque arriesga provisiones y tiempo. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.83"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue un nuevo compañero que conoce el terreno. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene indicaciones sobre las ruinas sin comprometerse con él. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.84"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre una alternativa que podría permitirle evitar a los soldados \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward gana tiempo, pero se expone a ser descubierto. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.85"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue acercarse a las tiendas principales y observar sus movimientos. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue desorganizar parte del campamento, aunque alerta a los refuerzos enemigos. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.86"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene información sobre la ubicación de la cámara donde se encuentra el artefacto. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre que uno de los miembros de su red de contactos podría estar traicionándolo. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.87"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue que el soldado revele parte de los secretos de la instalación. \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene la información que necesita, aunque el prisionero pierde la confianza en él. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.88"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue acercarse a la cámara sin perder tiempo buscando otros caminos. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward evita el acceso principal, aunque debe recorrer un camino más peligroso. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.89"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre que el artefacto emite una extraña energía y parece reaccionar ante la presencia humana. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre que el objeto está conectado a un antiguo mecanismo de seguridad. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.90"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward comienza a cuestionar si realmente merece la pena conseguir tanto poder. \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward empieza a imaginar cómo podría utilizar sus secretos para dominar las rutas comerciales y convertirse en uno de los hombres más poderosos del Caribe. \n\nTu reputacion aumenta")

    clave_escena = "Decision 3.90"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward comienza a cuestionar si realmente merece la pena conseguir tanto poder. \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward empieza a imaginar cómo podría utilizar sus secretos para dominar las rutas comerciales y convertirse en uno de los hombres más poderosos del Caribe. \n\nTu reputacion aumenta")

    clave_escena = "Capitulo 4"

    mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    clave_escena = "Decision 4.91"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward demuestra que confía en sus hombres y fortalece la relación con ellos. \n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward conserva el control de la información, aunque comienza a distanciarse de su tripulación. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 4.92"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue calmar los ánimos y demuestra que valora a su tripulación. \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward conserva el control de la información, aunque comienza a distanciarse de su tripulación. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.93"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward comienza a establecer una relación con la Hermandad. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward fortalece su posición entre los piratas del Caribe \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.94"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue iniciar una comunicación con sus representantes. \n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue atraer la atención de los líderes piratas. \n\nTu lealtad aumenta")

    clave_escena = "Decision 4.95"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre que la Hermandad lleva tiempo investigando las actividades templarias. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre que varios líderes estarían dispuestos a financiar su expedición. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.96"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward demuestra que está dispuesto a colaborar por el bien común.  \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward mantiene el control sobre el descubrimiento, aunque despierta las sospechas de la Hermandad. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.97"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue una alianza que podría fortalecer la posición de Nassau. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue mantener el control de la negociación, aunque algunos piratas consideran que está siendo demasiado ambicioso. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.98"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue evitar que el descontento se transforme en un motín. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward restablece el orden, aunque algunos marineros comienzan a perder la confianza en él. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.99"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward intenta evitar que la información llegue a manos de los Templarios. \n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward podría descubrir una red de espionaje mucho más grande. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 4.100"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward encuentra información sobre una organización que opera en distintos puertos del Caribe. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, " Edward consigue recursos para continuar la expedición, aunque pierde la oportunidad de investigar a fondo la organización. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.101"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward demuestra que la alianza es más importante que cualquier tesoro. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward protege el artefacto, aunque algunos aliados quedan separados durante el enfrentamiento \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.102"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward demuestra que no está dispuesto a abandonar a sus compañeros. \n\nTu humanidad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward mantiene el objetivo principal, aunque la tripulación comienza a cuestionar su compromiso con los aliados. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 4.103"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue devolverlo con vida al barco y recupera parte de su confianza. \n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre nuevos detalles sobre los planes enemigos. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 4.104"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue información valiosa y demuestra que está dispuesto a escuchar las circunstancias de sus hombres. \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward demuestra que no tolerará la colaboración con los Templarios, aunque pierde una posible fuente de información. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.105"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre una operación templaria destinada a controlar los principales puertos del Caribe. \n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue una interpretación parcial de la operación. \n\nTu lealtad aumenta")

    clave_escena = "Decision 4.106"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward debilita la capacidad de los Templarios para controlar el puerto. \n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue información que podría ayudar a detener sus planes. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 4.107"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue recursos militares que podrían ser decisivos en futuros enfrentamientos. \n\nTu reputacion aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue nuevos aliados y demuestra que está dispuesto a proteger a los inocentes. \n\nTu humanidad aumenta")

    clave_escena = "Decision 4.108"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene información sobre los siguientes movimientos de los Templarios. \n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward fortalece la relación con la Hermandad. \n\nTu lealtad aumenta")

    clave_escena = "Decision 4.109"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, " Edward consigue que los civiles conozcan el peligro y puedan prepararse. \n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, " Edward comienza a organizar una fuerza capaz de enfrentarse a los Templarios. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.110"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward fortalece las defensas de Nassau y prepara a sus hombres para resistir el ataque. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward intenta detener la amenaza desde su origen, aunque deja parte de la defensa en manos de sus aliados. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.111"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward intenta resolver el conflicto sin aumentar las pérdidas. \n\nTu humanidad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward busca descubrir los secretos de la organización antes de que puedan atacar nuevamente. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 4.112"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene una pista que podría conducirlo hasta la instalación. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue información sobre las personas que dirigen la organización. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.113"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene una pista importante, aunque pierde parte de sus recursos. \n\nTu reputacion aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue establecer una relación temporal con el comandante. \n\nTu humanidad aumenta")

    clave_escena = "Decision 4.114"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward se acerca a descubrir la entrada de la instalación. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward obtiene información sobre la estructura de la organización, aunque retrasa su expedición. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.115"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre registros sobre antiguas investigaciones templarias. \n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, " Edward descubre información sobre las relaciones y los contactos del comandante. \n\nTu humanidad aumenta")

    clave_escena = "Decision 4.116"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre los documentos ocultos del comandante. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue acceder a los documentos, aunque debe gastar parte de sus ganancias. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.117"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward consigue información fundamental para preparar la expedición definitiva. \n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward descubre que la influencia de los Templarios es mayor de lo que imaginaba. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.118"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward fortalece su relación con los Asesinos y consigue apoyo para la expedición. \n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward mantiene el control de la información y conserva una ventaja sobre sus enemigos. \n\nTu reputacion aumenta")

    clave_escena = "Decision 4.119"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, " Edward mantiene el ritmo de la expedición y evita dar tiempo a los Templarios para reorganizarse. \n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward fortalece sus fuerzas, aunque permite que los Templarios continúen preparando sus defensas. \n\nTu lealtad aumenta")

    clave_escena = "Decision 4.120"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward gana tiempo, aunque expone el barco a posibles peligros y enfrentamientos. \n\nTu reputacion aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward evita riesgos innecesarios y mantiene a sus hombres preparados para la expedición. \n\nTu lealtad aumenta")

    clave_escena = "Capitulo 4"

    mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    clave_escena = "Decision 5.121"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward organiza una expedición submarina y encuentra materiales de navegación y restos de una antigua expedición. Obtienes materiales. \n\nTu reputacion aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward encuentra a varios supervivientes escondidos entre las rocas. Algunos aseguran haber visto soldados templarios desembarcando durante la noche. Obtienes información sobre los enemigos. \n\nTu lealtad aumenta")

    clave_escena = "Decision 5.122"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward decide ofrecerles protección y ordena a la tripulación que los acompañe hasta el Jackdaw. \n\nTu humanidad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward aprovecha la situación para obtener información sobre los movimientos enemigos y descubre que buscan una antigua cámara \n\nTu conocimiento aumenta")

    clave_escena = "Decision 5.123"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward se sumerge entre los restos y consigue recuperar el objeto. \n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward examina los restos del barco y encuentra marcas que indican que transportaba documentos relacionados con el Observatorio. \n\nTu conocimiento aumenta")

    clave_escena = "Decision 5.124"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward utiliza herramientas para abrir la caja y consigue una herramienta antigua que podría servir para activar mecanismos desconocidos. \n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward decide devolver la caja a los supervivientes, quienes reconocen el símbolo grabado en ella y prometen recordar su gesto. \n\nTu humanidad aumenta")


    clave_escena = "Decision 5.125"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward ordena cambiar el rumbo y proteger el barco hasta que pase la tormenta. La tripulación consigue mantenerse a salvo.")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward decide aprovechar el viento para avanzar rápidamente. El Jackdaw consigue atravesar las aguas peligrosas, aunque sufre algunos daños. \n\nTu reputacion aumenta")

    clave_escena = "Decision 5.126"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward ordena reparar la estructura del barco para garantizar una navegación segura.\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide mejorar el armamento del Jackdaw para estar preparado ante cualquier ataque templario. \n\nTu reputacion aumenta")

    clave_escena = "Decision 5.127"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward estudia las inscripciones y descubre una ruta que conduce hacia el interior de la isla.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward encuentra huellas, herramientas abandonadas y restos de un campamento que conducen hacia las montañas.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.128"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward organiza el cruce utilizando las herramientas disponibles y consigue llegar al otro lado.\n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una interpretación parcial. \n\nTu humanidad aumenta")

    clave_escena = "Decision 5.129"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward coloca la lente frente a la inscripción y descubre un mensaje que señala la ubicación de un templo subterráneo. Obtienes información sobre el templo.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward encuentra a un anciano que conoce algunos de los símbolos. Gracias a sus conocimientos consigue una traducción parcial.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.130"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide acercarse directamente al templo y descubre que la entrada está protegida por antiguos mecanismos.\n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward rodea la montaña y descubre una abertura oculta entre las rocas.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 5.131"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward descubre que el guardián fue construido para proteger el conocimiento de los antiguos.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward manipula los engranajes y consigue mover parcialmente la figura, aunque provoca un fuerte ruido que alerta a posibles enemigos.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.132"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward compara las inscripciones con los documentos que ha reunido durante su viaje y consigue interpretar el acertijo. \n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward examina las paredes y encuentra dibujos que representan la posición de los astros. Con ellos logra descubrir una posible solución.\n\nTu humanidad aumenta")

    clave_escena = "Decision 5.133"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward estudia la dirección de la luz y consigue activar el mecanismo.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward descubre una palanca oculta detrás de una de las columnas y consigue abrir parcialmente la puerta.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.134"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward coloca el amuleto en el mecanismo y la puerta comienza a abrirse lentamente.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward examina la entrada y descubre un sistema alternativo que permite desbloquear la puerta.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.135"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward descubre registros sobre la creación de los artefactos antiguos y encuentra referencias al Observatorio.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward encuentra monedas, piezas antiguas y pequeños objetos que podrían financiar futuras expediciones.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.136"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward descubre que los antiguos construyeron numerosos dispositivos capaces de almacenar y transmitir información.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward encuentra registros que demuestran que la Orden lleva generaciones buscando el control de los artefactos antiguos.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.137"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward sigue los rastros y descubre que el explorador fue arrastrado hacia una zona inferior del templo.\n\nTu humanidad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide que no puede retrasar la misión y ordena a la tripulación avanzar hacia el centro del templo.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 5.138"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward utiliza las llaves encontradas en la zona y permite que los cautivos recuperen su libertad.\n\nTu humanidad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward exige conocer toda la información que poseen sobre los Templarios y descubre que existe una entrada protegida hacia la cámara principal.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 5.139"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide seguir un camino alternativo para evitar las trampas.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que los riesgos forman parte de la expedición y decide avanzar por la ruta prevista\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.140"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward retira cuidadosamente la pieza de su pedestal y obtiene el tercer fragmento del mapa.\n\nTu conocimiento aumenta")
        objetos["Mapa completo"] = True
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward dibuja todos los símbolos y conserva una copia de la información sin alterar la estructura. Obtienes información parcial.\n\nTu humanidad aumenta")

    clave_escena = "Decision 5.141"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward coloca las piezas sobre una mesa y consigue reconstruir el mapa definitivo. Obtienes el mapa definitivo. \n\nTu conocimiento aumenta")
        objetos["Mapa completo"] = True
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward contrata a un especialista que reconstruye las coordenadas utilizando las pistas disponibles, aunque el resultado no es completamente preciso. \n\nTu reputacion aumenta")

    clave_escena = "Decision 5.142"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward utiliza las coordenadas exactas y establece una ruta directa hacia la isla.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide navegar utilizando las referencias incompletas y asume el riesgo de desviarse de la ruta.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.143"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward ordena apagar las luces y aproximarse discretamente para descubrir qué información transporta el barco enemigo.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward prepara los cañones y ordena atacar antes de que los Templarios puedan organizar una defensa.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.144"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward ordena mantenerlo con vida y le exige que revele todo lo que sabe sobre el Observatorio.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward consigue los documentos del capitán y descubre referencias a una ruta secreta que conduce hasta la última isla.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.145"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward conserva la carta y descubre que contiene información sobre una entrada secreta. Obtienes la carta de navegación templaria.\n\nTu conocimiento aumenta")
        objetos["Carta de navegacion"] = True
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward entrega una copia a sus compañeros para que todos puedan conocer la ruta y preparar la expedición.\n\nTu lealtad aumenta")

    clave_escena = "Decision 5.146"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward rompe sus cadenas y les permite abandonar el barco.\n\nTu humanidad aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward les ofrece unirse al Jackdaw y participar en la expedición. Algunos aceptan convertirse en parte de su tripulación.\n\nTu lealtad aumenta")

    clave_escena = "Decision 5.147"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward aprovecha la oscuridad para acercarse a la costa sin llamar demasiado la atención.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward espera a que salga el sol y organiza un desembarco con mayor visibilidad.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.148"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide ascender por la montaña y descubre varios puestos de vigilancia templarios.\n\nTu reputacion aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward encuentra una abertura escondida que conduce hacia una zona cercana al Observatorio.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 5.149"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward estudia la estructura y descubre varios accesos protegidos que podrían utilizarse para entrar sin llamar la atención.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             ". Edward reúne a sus hombres y organiza un ataque para abrirse paso hasta la entrada principal.\n\nTu reputacion aumenta")

    clave_escena = "Decision 5.150"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward examina las indicaciones del documento y descubre un acceso secreto que conduce al interior del Observatorio.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward explora los alrededores de la estructura hasta encontrar una abertura entre las ruinas. El recorrido consume recursos y retrasa la entrada.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.151"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward ordena a su tripulación que permanezca fuera mientras él investiga el lugar.\n\nTu humanidad aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que necesitará toda la ayuda posible para enfrentarse a los Templarios.\n\nTu lealtad aumenta")

    clave_escena = "Decision 6.152"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward examina los dispositivos y consigue detener temporalmente el sistema de vigilancia.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide no perder tiempo y cruza el corredor antes de que los mecanismos puedan reaccionar.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.153"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward encuentra información sobre el origen del artefacto y descubre que los Templarios llevan años intentando utilizarlo.\n\nTu conocimiento aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward descubre que los Precursores realizaron pruebas con el Observatorio mucho antes de la aparición de los Templarios.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 6.154"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide confiar en sus palabras y rompe sus cadenas. El hombre promete ayudarlo a detener los planes templarios.\n\nTu humanidad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward exige que explique lo que sabe. El prisionero revela algunos secretos del Observatorio, aunque comienza a desconfiar de él.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 6.155"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward estudia los documentos y descubre cómo se conecta el Corazón con el Observatorio.\n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que ese conocimiento es demasiado peligroso y destruye parte de los registros para impedir que los Templarios los recuperen.\n\nTu humanidad aumenta")

    clave_escena = "Decision 6.156"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide que los Templarios no deben conseguir semejante poder y jura detener sus planes.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que podría aprovechar la información del Observatorio para conseguir riquezas, influencia y poder sobre el Caribe.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.157"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward finge aceptar la propuesta para obtener acceso a los secretos de los Templarios y descubrir sus verdaderas intenciones.\n\nTu reputacion aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward se niega a colaborar con la Orden y deja claro que no permitirá que utilicen el artefacto para someter a los pueblos del Caribe.\n\nTu humanidad aumenta")

    clave_escena = "Decision 6.158"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward corre hacia la biblioteca para evitar que los documentos sean destruidos o robados durante el enfrentamiento.\n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward abandona el archivo y busca a sus compañeros para ayudarlos a escapar del ataque.\n\nTu lealtad aumenta")

    clave_escena = "Decision 6.159"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward organiza la retirada y consigue sacar a varios marineros del peligro.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide quedarse luchando para impedir que los soldados lleguen a los documentos antiguos.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.160"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward examina los símbolos y descubre que el sistema está conectado directamente con el Corazón de Ébano.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward intenta interrumpir el funcionamiento de la cámara para evitar que los Templarios puedan activarla.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.161"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "El amuleto encaja perfectamente en una cavidad y permite abrir un compartimento oculto con información sobre la cámara de control.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Si tampoco la tienes, buscar la secuencia en el archivo. Edward consigue encontrar una referencia al mecanismo mediante los documentos disponibles, aunque pierde tiempo investigando.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.162"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward utiliza las pistas reunidas y consigue activar correctamente el mecanismo.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward intenta encontrar una combinación diferente para abrir el sistema. El mecanismo reacciona de forma inesperada y provoca una descarga de energía.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.163"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward examina las proyecciones y descubre que el Observatorio tiene ciertas limitaciones y necesita mantener conexiones con los antiguos mecanismos para funcionar correctamente.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward utiliza el sistema para observar a diferentes gobernantes y descubre que los Templarios ya tienen información sobre importantes figuras políticas.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.164"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward observa las imágenes y descubre que su llegada al Observatorio no fue completamente accidental, pues los Templarios habían seguido sus movimientos durante meses.\n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward se niega a seguir contemplando sus recuerdos y desconecta el mecanismo antes de que revele más información.\n\nTu humanidad aumenta")

    clave_escena = "Decision 6.165"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide investigar las demás estructuras para descubrir quién construyó el sistema y cuál era su verdadero propósito.\n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que no necesita conocer toda su historia y que lo importante es impedir que los Templarios vuelvan a utilizarla.\n\nTu humanidad aumenta")

    clave_escena = "Decision 6.166"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward le explica que ningún hombre debería tener el derecho de controlar la voluntad de los demás.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que el comandante representa una amenaza demasiado grande y decide impedir que continúe con sus planes.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.167"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward coordina el combate con sus compañeros y consigue derrotar a los soldados que protegen la cámara. Durante la batalla encuentra un amuleto ceremonial entre las pertenencias de un antiguo guardián. Obtienes el amuleto ceremonial.\n\nTu lealtad aumenta")
        objetos["Amuleto ceremonial"] = True
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward deja el combate en manos de sus compañeros y persigue al comandante por los corredores. Aunque consigue hacerlo retroceder, pierde la oportunidad de recuperar algunos objetos de la cámara.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.168"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward guarda el documento y descubre información que podría permitirle controlar o detener el Observatorio. Obtienes un registro del Observatorio.\n\nTu conocimiento aumenta")
        objetos["Registrso del observatorio"] = True
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que el conocimiento podría resultar demasiado peligroso y destruye el registro antes de que alguien pueda recuperarlo.\n\nTu humanidad aumenta")

    clave_escena = "Decision 6.169"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward explora el corredor y encuentra una serie de inscripciones relacionadas con los antiguos guardianes del Observatorio.\n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que los soldados templarios podrían regresar y decide asegurar el acceso principal para proteger a sus compañeros.\n\nTu lealtad aumenta")

    clave_escena = "Decision 6.170"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Si Edward consiguió el amuleto en el punto 167, lo coloca en la puerta y consigue abrirla sin dificultad.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward necesita la herramienta antigua obtenida en el punto 124. Si tampoco la tiene, deberá pedir ayuda al explorador para encontrar una forma de abrir la puerta.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.171"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide comprobar qué sucede cuando el artefacto se conecta directamente con el mecanismo principal.\n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que activar el altar podría provocar consecuencias desconocidas y decide conservar el artefacto bajo su protección.\n\nTu humanidad aumenta")

    clave_escena = "Decision 6.172"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward permanece atento y descubre que el artefacto fue diseñado para proteger determinados conocimientos, no para gobernar a la humanidad.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que los antiguos no pueden decidir qué debe hacerse con su descubrimiento y continúa investigando el mecanismo.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.173"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward interrumpe el funcionamiento del altar y evita que la energía siga aumentando, aunque pierde parte de la información que estaba a punto de descubrir.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide mantener activo el mecanismo para descubrir todo lo que oculta, aun sabiendo que sus compañeros podrían estar en peligro.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.174"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward abandona temporalmente la investigación y ayuda a su compañero a salir de la zona peligrosa.\n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward le indica que se refugie mientras él intenta completar la investigación antes de que el mecanismo se detenga.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 6.175"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward acepta conversar con el comandante y consigue un breve acuerdo para permitir la evacuación de los heridos.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward desconfía de la propuesta y ordena a sus aliados prepararse para resistir un nuevo ataque.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.176"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward acepta colaborar con los Asesinos y les entrega la información necesaria para investigar el Observatorio.\n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que ninguna organización debería controlar semejante poder y decide guardar la información para sí mismo.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 6.177"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward reúne a sus compañeros y les permite elegir libremente si desean permanecer en la expedición o regresar a Nassau.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward recuerda que todos aceptaron formar parte de la expedición y exige que cumplan su compromiso.\n\nTu reputacion aumenta")

    clave_escena = "Decision 6.178"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward comunica a los habitantes que los Templarios pretenden utilizar el Observatorio para controlar los territorios del Caribe y les pide que se preparen.\n\nTu humanidad aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward transmite los descubrimientos a los Asesinos y a los capitanes piratas que todavía apoyan su causa.\n\nTu lealtad aumenta")

    clave_escena = "Decision 6.179"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward organiza la salida de sus compañeros y busca una ruta segura para abandonar el edificio sin dejar a nadie atrás.\n\nTu humanidad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide recuperar el artefacto y protegerlo antes de abandonar el Observatorio, aunque eso retrase la evacuación.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 6.180"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide completar la activación del Observatorio y descubrir todos los secretos que los Precursores dejaron atrás.\n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide que el conocimiento del Observatorio es demasiado peligroso y evita que el mecanismo vuelva a activarse.\n\nTu humanidad aumenta")

    clave_escena = "Decision 7.181"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward envía mensajes a los capitanes piratas y a los representantes de la Hermandad para reunir fuerzas y preparar la defensa del Caribe.\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward utiliza sus conocimientos para hacer creer al enemigo que el Corazón de Ébano se encuentra en otra isla, intentando desviar su atención.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.182"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward ordena a sus barcos formar una línea de combate y preparar sus armas para enfrentarse directamente a la flota enemiga.\n\nTu reputacion aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward propone utilizar los conocimientos de navegación de sus aliados para buscar una ruta que permita sorprender a los barcos templarios.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 7.183"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward ordena a su tripulación apoyar a las embarcaciones más dañadas y evitar que los Templarios las hundan.\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward concentra sus esfuerzos en destruir el barco principal de la flota, donde se encuentra el comandante templario.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.184"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward ordena acercar el Jackdaw y salvar a los supervivientes antes de que el barco desaparezca bajo el agua.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide aprovechar el momento para recuperar pólvora, munición y materiales que podrían resultar fundamentales para continuar la guerra.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.185"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward permite que Reed explique su estrategia y descubre una posible oportunidad para debilitar a la flota templaria.\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que la situación exige decisiones rápidas y asume personalmente el control de las embarcaciones aliadas.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.186"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward ordena explorar los canales y las pequeñas entradas costeras para encontrar un camino que permita evitar a los barcos templarios.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward reúne a sus capitanes y prepara un ataque directo para abrirse paso hasta el puerto.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.187"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward ordena transformar la isla en un refugio temporal y permite que los supervivientes reciban atención y protección.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide convertir la isla en un punto de reunión para los barcos aliados y almacenar suministros para los próximos enfrentamientos.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.188"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward encuentra una cámara secreta que contiene una daga ceremonial utilizada por antiguos miembros de la Hermandad. Obtienes la daga ceremonial.\n\nTu conocimiento aumenta")
        objetos["Daga ceremonial"] = True
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward descubre información sobre los primeros Asesinos que llegaron al Caribe y sus enfrentamientos contra los Templarios. Obtienes información sobre la Hermandad.\n\nTu lealtad aumenta")

    clave_escena = "Decision 7.189"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide colaborar con la Hermandad y permite que sus miembros participen en la lucha contra los Templarios.\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que los piratas deben resolver sus propios conflictos y decide no permitir que los Asesinos intervengan en la guerra.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.190"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward reparte las riquezas entre los capitanes y los marineros que han participado en la guerra, fortaleciendo la confianza de sus compañeros.\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward guarda la mayor parte del tesoro para mejorar el Jackdaw y conseguir una posición de mayor poder entre los piratas.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.191"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward reúne a sus aliados y regresa al puerto para proteger a sus habitantes y evitar que los enemigos se apoderen de la ciudad.\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide adelantarse a los Templarios y dirigir un ataque contra su instalación principal para impedir que organicen la invasión.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.192"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que los soldados no tienen por qué pagar por las decisiones de sus superiores y decide ponerlos en libertad.\n\nTu humanidad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward negocia con los Templarios para obtener datos sobre sus operaciones a cambio de liberar a los prisioneros.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 7.193"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward permite que el hombre explique todo lo que sabe y descubre que existe una red de informantes templarios infiltrados en diferentes puertos del Caribe.\n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que la Hermandad tiene más experiencia investigando a los Templarios y decide dejar que se encargue del informante.\n\nTu lealtad aumenta")

    clave_escena = "Decision 7.194"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward organiza una búsqueda de documentos y comunicaciones para descubrir los movimientos de los comandantes enemigos y anticiparse a sus decisiones.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide atacar las embarcaciones que transportan recursos para impedir que los Templarios puedan continuar fortaleciendo su ejército.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.195"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward respeta su decisión y le permite abandonar la alianza junto con los marineros que deseen acompañarlo.\n\nTu humanidad aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward le explica que abandonar la guerra ahora podría permitir que los Templarios conquisten Nassau y sometan a los piratas.\n\nTu lealtad aumenta")

    clave_escena = "Decision 7.196"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward reparte las provisiones entre todos los marineros, asegurándose de que nadie quede sin alimentos durante la expedición.\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide guardar los suministros para garantizar que el Jackdaw tenga suficientes recursos durante la batalla decisiva.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.197"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward estudia los símbolos y descubre una ruta marítima poco conocida que permite acercarse a la fortaleza sin atravesar las principales patrullas enemigas.\n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward contrata a un navegante que conoce las corrientes del Caribe y consigue una ruta alternativa para llegar hasta la fortaleza.\n\nTu lealtad aumenta")

    clave_escena = "Decision 7.198"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward aborda el barco y encuentra documentos que revelan que perteneció a una expedición encargada de transportar información relacionada con el Observatorio.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward ordena registrar las bodegas y consigue recuperar monedas, materiales y suministros abandonados por sus antiguos tripulantes.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.199"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward revisa los documentos del capitán y encuentra una carta que menciona una reunión secreta con un alto comandante templario.\n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward sigue las señales de los marineros y encuentra a varios supervivientes escondidos en una pequeña isla cercana.\n\nTu humanidad aumenta")

    clave_escena = "Decision 7.200"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward le ofrece unirse a la alianza pirata y promete repartir las recompensas si consiguen derrotar a los Templarios.\n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward negocia con él para obtener las coordenadas de la fortaleza y le permite permanecer al margen de la guerra.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 7.201"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward roba los documentos y descubre que el líder está preparando una última operación para controlar el Corazón de Ébano.\n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide incendiar los documentos para impedir que los Templarios puedan continuar utilizando la información almacenada.\n\nTu humanidad aumenta")

    clave_escena = "Decision 7.202"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward investiga los registros y consigue identificar al líder templario, descubriendo que su verdadero objetivo es controlar el Caribe desde el Observatorio.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward decide aprovechar la información para amenazar al líder y exigir riquezas, territorios y el abandono de sus operaciones.\n\nTu reputacion aumenta")

    clave_escena = "Decision 7.203"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward exige que revele todo lo que sabe sobre los planes del comandante, sus aliados y la ubicación del Corazón de Ébano.\n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward acepta negociar su libertad a cambio de que los Templarios detengan temporalmente sus ataques contra los piratas.\n\nTu humanidad aumenta")

    clave_escena = "Decision 7.204"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward promete que ningún hombre tendrá el derecho de gobernar mediante el miedo y el control. Decide dirigir a sus aliados para liberar los territorios ocupados por los Templarios.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward considera que, si consigue derrotar a los Templarios y controlar el Corazón de Ébano, podrá convertirse en el hombre más poderoso del Caribe.\n\nTu reputacion aumenta")

    clave_escena = "Decision 8.205"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Obtienes información sobre la cámara central. \n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu humanidad aumenta")

    clave_escena = "Decision 8.206"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Es mejor utilizar una ruta segura, que ya conoces\n\nTu reputacion aumenta")

    clave_escena = "Decision 8.207"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Recuperas un documento antiguo.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes una copia del documento.\n\nTu reputacion aumenta")

    clave_escena = "Decision 8.208"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Al no conocer la verdad, decides que es mejor dejar este conocimiento bajo el cuidado de la Hermandad\n\nTu lealtad aumenta")

    clave_escena = "Decision 8.209"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Aprovechas el poder que contiene el Corazon y poder usarlo contra los Templarios.\n\nTu reputacion aumenta")

    clave_escena = "Decision 8.210"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes más poder sobre el Caribe\n\nTu reputacion aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward se mantiene fiel a sus principios y evita que los Templarios utilicen el artefacto para controlar a los demás\n\nTu humanidad aumenta")

    clave_escena = "Decision 8.211"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres dónde está el aliado.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Empiezas a reconstruir sus últimos movimientos utilizando las pistas disponibles, aunque sea imprecisa obtienes una ubicación aproximada.\n\nTu reputacion aumenta")

    clave_escena = "Decision 8.212"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu lealtad aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Decides dividir los riesgos y haces que el aliado consiga escapar por su cuenta\n\nTu humanidad aumenta")

    clave_escena = "Decision 8.213"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Desbloqueas el mecanismo.\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu reputacion aumenta")

    clave_escena = "Decision 8.214"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu humanidad aumenta")

    clave_escena = "Decision 8.215"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Gracias a esto obtienes el dominio económico del Caribe.\n\nTu reputacion aumenta")

    clave_escena = "Decision 8.216"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")

    clave_escena = "Decision 8.217"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "El traidor es expulsado antes de que pueda revelar más información\n\nTu reputacion aumenta")

    clave_escena = "Decision 8.218"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Logras impedir que los templarios tengan información sobre los antiguos.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 8.219"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu humanidad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Obtienes información sobre los próximos movimientos de los templarios y poder actuar antes.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 8.220"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "La tripulación se siente confiada aun sin saber que pasara.\n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")

    clave_escena = "Decision 8.221"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu reputacion aumenta")
        objetos["Corazon de ebano"] = True
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu humanidad aumenta")

    clave_escena = "Decision 8.222"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Descubres el procedimiento de seguridad.\n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Obtienes instrucciones alternativas.\n\nTu lealtad aumenta")

    clave_escena = "Decision 8.223"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "garantizas que los Templarios no puedan utilizarlo contra los habitantes del Caribe\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "conservas el Corazón de Ébano sabiendo que es el único capaz de impedir que otros abusen de su poder\n\nTu reputacion aumenta")

    clave_escena = "Decision 8.224"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "algunos deciden abandonar la expedición y no volver a navegar con él\n\nTu humanidad aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "la tripulación que continua luchando a su lado.\n\nTu lealtad aumenta")

    clave_escena = "Decision 9.225"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu reputacion aumenta")

    clave_escena = "Decision 9.226"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Ignoras tus propios intereses\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Consigues tierras fortaleciendo el poder de los piratas\n\nTu reputacion aumenta")

    clave_escena = "Decision 9.227"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "permites que los Asesinos participen en la reconstrucción del Caribe\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "mantienes la independencia de los piratas\n\nTu reputacion aumenta")

    clave_escena = "Decision 9.228"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "aunque sus explicaciones puedan resultar difíciles de comprender obtienes todos los consejos posibles\n\nTu conocimiento aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu reputacion aumenta")

    clave_escena = "Decision 9.229"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "abandonas la búsqueda de conocimientos antiguos\n\nTu humanidad aumenta")

    clave_escena = "Decision 9.230"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Esto hace posible poder consultarlos en el futuro\n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu humanidad aumenta")

    clave_escena = "Decision 9.231"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "salvas los barcos y a los hombres que han luchado junto a Edward.\n\nTu lealtad aumenta")

    clave_escena = "Decision 9.232"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Esto ayudara a que los enemigos no puedan recuperar el artefacto\n\nTu conocimiento aumenta")
    else:
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu lealtad aumenta")

    clave_escena = "Decision 9.233"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "eliminas los documentos y evitas que alguien pueda utilizarlos para conseguir poder\n\nTu humanidad aumenta")

    clave_escena = "Decision 9.234"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Permites que se encargue de custodiar un artefacto tan peligroso\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Decides conservar el Corazon y tenerlo bajo tu cuidado.\n\nTu reputacion aumenta")

    clave_escena = "Decision 9.235"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "permites que todos participen en las decisiones del Caribe\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "Te conviertes en el líder.\n\nTu reputacion aumenta")

    clave_escena = "Decision 9.236"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward deja atrás su pasado y comienza una nueva vida lejos de la violencia y la ambición\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward permanece en el mar y siguiera defendiendo su libertad como capitán del Jackdaw\n\nTu reputacion aumenta")

    clave_escena = "Decision 9.237"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Esto ayuda a quienes han sufrido las consecuencias de la guerra\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "utilizas los recursos para fortalecer los barcos y garantizar que los piratas puedan defenderse de futuras amenazas\n\nTu reputacion aumenta")

    clave_escena = "Decision 9.238"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Te unes a la Hermandad para ir contra el control templario\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion, "No te unes\n\nTu reputacion aumenta")

    clave_escena = "Decision 9.239"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Edward confiar definitivamente en la Hermandad\n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Mantienes guardada su ubicación para evitar que cualquier organización pueda encontrarlo.\n\nTu conocimiento aumenta")

    clave_escena = "Decision 10.240"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Proteges el tesoro y los recursos que Edward ha conseguido después de tantos años de sacrificios\n\nTu reputacion aumenta")

    clave_escena = "Decision 10.241"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward asume toda la responsabilidad y evita depender de personas que podrían volver a traicionarlo\n\nTu reputacion aumenta")

    clave_escena = "Decision 10.242"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Tus compañeros están felices de recibir una parte del tesoro\n\nTu lealtad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "conservas las riquezas para financiar sus propios proyectos y asegurar su futuro\n\nTu reputacion aumenta")

    clave_escena = "Decision 10.243"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Tu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "Evitas que estalle otra guerra.\n\nTu humanidad aumenta")

    clave_escena = "Decision 10.244"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion, "garantizas que el puerto vuelva a prosperar\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "fortaleces sus barcos y mantienes una fuerza naval capaz de proteger sus intereses en el Caribe\n\nTu reputacion aumenta")

    clave_escena = "Decision 10.245"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "esto evita que sus conocimientos desaparezcan y garantizan que se utilice indebidamente\n\nTu conocimiento aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Decides que esmejor sellar definitivamente las entradas para impedir que alguien vuelva a utilizar los mecanismos del Observatorio\n\nTu humanidad aumenta")

    clave_escena = "Decision 10.246"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "permitir que se custodie el artefacto para proteger a la humanidad\n\nTu lealtad aumenta")
    else:
        conocimiento += 1
        mostrar_consecuencia(stdscr, eleccion, "Conservas el artefacto\n\nTu conocimiento aumenta")

    clave_escena = "Decision 10.247"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        lealtad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "continuar junto a sus compañeros y mantener unida la tripulación que lo ha acompañado durante toda su aventura\n\nTu lealtad aumenta")
    else:
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "cada marinero decide libremente qué hacer con su vida\n\nTu humanidad aumenta")

    clave_escena = "Decision 10.248"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward ayuda a Nassau sin imponer su autoridad alguna.\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward asume el control de Nassau para garantizar su seguridad y prosperidad\n\nTu reputacion aumenta")

    clave_escena = "Decision 10.249"

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones)

    if eleccion.id == "opcA":
        humanidad += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward renuncia a la posibilidad de convertirse en gobernante\n\nTu humanidad aumenta")
    else:
        reputacion += 1
        mostrar_consecuencia(stdscr, eleccion,
                             "Edward utilizara todo lo que ha conseguido para convertirse en el hombre más poderoso del Caribe\n\nTu reputacion aumenta")

 #FINAL

    clave_escena = "Decision 10.250"

    atributos = {
        "lealtad": lealtad,
        "reputacion": reputacion,
        "conocimiento": conocimiento,
        "humanidad": humanidad
    }

    eleccion = mostrar_escena(stdscr, clave_escena, dialogos, opciones, atributos)

    if eleccion is None:
        return None

    mostrar_consecuencia(stdscr, eleccion, f"Final: {eleccion.atributo}")

    if eleccion.atributo == "reputacion":
        clave_escena = "Final 1"
    elif eleccion.atributo == "humanidad":
        clave_escena = "Final 2"
    elif eleccion.atributo == "lealtad":
        clave_escena = "Final 3"
    elif eleccion.atributo == "conocimiento":
        clave_escena = "Final 2"

    mostrar_escena(stdscr, clave_escena, dialogos, opciones, atributos)

    #Escena de final de juego
    clave_escena = "Fin juego"

    mostrar_escena(stdscr, clave_escena, dialogos, opciones, atributos)