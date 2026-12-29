#librerias
from machine import Pin, I2C
import time
import ssd1306
#Estado
StateMachine = [0,1,2,3,4,5] #[idel,counting,settings,done,error,mantenimiento]
StateMachineValue = 0
StateMachineSelected = StateMachine[StateMachineValue]
#Escala de conteo
CountScales = [1,10,100]
CountValue = 0
CountSelected = CountScales[CountValue]
#Conteo
CountLimit = 1000000
totalCount = 0
objetiveCount = 5
#pines
displaySDA = Pin(0)
displaySCK = Pin(1)
pinSSR = Pin(2, Pin.OUT, value = 0) #Motor trifasico de la banda transportadora (LED amarillo)
botonStart = Pin(3, Pin.IN, Pin.PULL_UP) #Start - Stop/ +Scale
botonReset = Pin(4, Pin.IN, Pin.PULL_UP) #Reset count/ -Scale
botonSettings = Pin(5, Pin.IN, Pin.PULL_UP) #Settings/ 0: idel, 1: counting, 2: settings
botonScale = Pin(6, Pin.IN, Pin.PULL_UP) #Scale/ 1,10,100
pinMotores = Pin(7,Pin.OUT, value = 0) #Motor de vibraciones y molino (LED Azul)
pinBuzz = Pin(8,Pin.OUT, value = 0) #Pitido cuando termine (LED rojo)
pinSensor = Pin(9, Pin.IN, Pin.PULL_UP) #positivo del foto transistor
#Display
i2c = I2C(0, scl=displaySCK, sda=displaySDA)
oled = ssd1306.SSD1306_I2C(128, 64, i2c)
y = 0
#Otros
tiempo_ultimo = 0
#Botonera
Botones = [botonStart,botonReset,botonSettings,botonScale]
#Medir tiempo
tiempoActual = 0
ultimaComprobacionBoton = 0
intervaloBoton = 250
intervaloAntirrebote = 5
BuzzerAlert = 0
#Textos
ConteoText = ["Listo para","contar a ","Start: Iniciar","Setting: Cambia","r objetivo"]
ContandoText = ["Contando...","Llevo "," de ","Start: Pausar","Reset: Reiniciar"]
AjustesText = ["Objetivo: ","Escala: ","Start: +","Reset: -","Settings: back"]
AlertsText = ["Objetivo alcanza","do!","fueron contadas "," piezas.","Ocurrio un error!","Se contaron ","y se esperaban ","Scale: OK"]
MantenimientoText = ["Mantenimiento","Acciones recomen","dadas:","Lubricar motores","Limpieza de band","a y sensor","Scale: OK"]
#Mantenimiento
CiclosUso = 0
CiclosMantenimiento = 100
PiezasAbsolutas = 0
PiezasMantenimiento = 1000
AvisoContext = 0
AvisoText = ["",""]
MantenimientosAplicados = 0
#guaradar mantenimiento
def guardar_registro(Ciclos,Piezas,Aplicados):
    with open("Mantenimiento.txt","w") as archivo:
        archivo.write(f"Ciclos Uso:{Ciclos}\n")
        archivo.write(f"Piezas Absolutas:{Piezas}\n")
        archivo.write(f"Mantenimientos Aplicados cada 100 ciclos o 10000 piezas:{Aplicados}")
    print("Se guardo el registro")
#cargar mantenimiento
def leer_registro():
    global CiclosUso, PiezasAbsolutas, MantenimientosAplicados
    try:
        with open("Mantenimiento.txt","r") as archivo:
            contenido = archivo.readlines()
            CiclosUso = int(contenido[0].split(":")[1].strip())
            PiezasAbsolutas = int(contenido[1].split(":")[1].strip())
            MantenimientosAplicados = int(contenido[2].split(":")[1].strip())
            print(f"Ciclos={CiclosUso},Piezas={PiezasAbsolutas},aplicados={MantenimientosAplicados}")
    except OSError:
        print("No hay registros previos")
        guardar_registro(CiclosUso,PiezasAbsolutas,MantenimientosAplicados)
#Sugerir mantenimiento
def mantenimiento_mostrar():
    global CiclosUso, CiclosMantenimiento, PiezasAbsolutas, PiezasMantenimiento, StateMachineSelected, AvisoContext, AvisoText, MantenimientoText
    if(CiclosUso > CiclosMantenimiento):
        change_state_machine(5)
        CiclosUso = 0
        AvisoContext = 1
    else:
        AvisoContext = 0
    if(PiezasAbsolutas > PiezasMantenimiento):
        change_state_machine(5)
        PiezasAbsolutas = 0
        AvisoContext = 2
    else:
        AvisoContext = 0
    if(AvisoContext == 0):
        change_state_machine(0)
    elif(AvisoContext == 1):
        AvisoText = [f"{MantenimientoText[3]}",""]
    elif(AvisoContext == 2):
        AvisoText = [f"{MantenimientoText[4]}",f"{MantenimientoText[5]}"]
#Detectar piezas
def detectar_objetos(pin):
    global pinSensor, totalCount, PiezasAbsolutas, StateMachineSelected, tiempo_ultimo
    ahora = time.ticks_ms()
    if(time.ticks_diff(ahora,tiempo_ultimo) > intervaloAntirrebote):
        tiempo_ultimo = ahora
        if(StateMachineSelected == 1):
            totalCount += 1
            PiezasAbsolutas += 1
pinSensor.irq(trigger=Pin.IRQ_FALLING, handler=detectar_objetos)
#Dibujar en pantalla
def dibujar_en_pantalla(Line0,Line1,Line2,Line3,Line4,Line5,Line6,Line7):
    oled.fill(0)
    oled.text(Line0,0,0)
    oled.text(Line1,0,8)
    oled.text(Line2,0,16)
    oled.text(Line3,0,24)
    oled.text(Line4,0,32)
    oled.text(Line5,0,40)
    oled.text(Line6,0,48)
    oled.text(Line7,0,56)
    oled.show()
#Cambio de maquina de estado
def change_state_machine(newState):
    global StateMachine, StateMachineValue, StateMachineSelected
    StateMachineValue = newState
    StateMachineSelected = StateMachine[StateMachineValue]
#Actuador motores
def actuar_motores(newVal):
    pinSSR.value(newVal)
    pinMotores.value(newVal)
#Entrada start
def boton_start():
    global objetiveCount, StateMachine, StateMachineSelected, CountSelected, CountLimit,Texts
    if(StateMachineSelected == 0):
        change_state_machine(1)
        actuar_motores(1)
    elif(StateMachineSelected == 1):
        change_state_machine(0)
        actuar_motores(0)
    elif(StateMachineSelected == 2):
        actuar_motores(0)
        if(objetiveCount < CountLimit):
            objetiveCount += CountSelected
#Entrada reset
def boton_reset():
    global totalCount, objetiveCount, StateMachine, StateMachineSelected, CountSelected, Texts
    if(StateMachineSelected == 0) or (StateMachineSelected == 1):
        totalCount = 0
        actuar_motores(0)
        change_state_machine(0)
    elif(StateMachineSelected == 2):
        if(objetiveCount > CountSelected):
            objetiveCount -= CountSelected
#Entrada settings
def boton_settings():
    global StateMachineSelected, Texts
    if(StateMachineSelected == 0):
        change_state_machine(2)
    elif(StateMachineSelected == 2):
        change_state_machine(0)
#Entrada Scale
def boton_scale():
    global StateMachineSelected, CountSelected, CountScales, CountValue, totalCount, Texts, MantenimientosAplicados, BuzzerAlert
    if(StateMachineSelected == 2):
        CountValue += 1
        if(CountValue > 2): CountValue = 0
        CountSelected = CountScales[CountValue]
    elif(StateMachineSelected == 3 or StateMachineSelected == 4):
        mantenimiento_mostrar()
        totalCount = 0
        BuzzerAlert = 0
    elif(StateMachineSelected == 5):
        change_state_machine(0)
        MantenimientosAplicados += 1
#Evento de los botones
def botones_acciones(id_boton):
    textoBoton = str(id_boton)
    if "GPIO" in textoBoton:
        num_str = textoBoton.split("GPIO")[1].split(",")[0].replace(")","").strip()
        id_pin = int(num_str)
    if(id_pin == 3):
        boton_start()
    elif(id_pin == 4):
        boton_reset()
    elif(id_pin == 5):
        boton_settings()
    elif(id_pin == 6):
        boton_scale()
#Pitido
def pitido():
    global BuzzerAlert
    sonido = False
    veces = 6
    if BuzzerAlert == 0:
        for p in range(veces):
            sonido = not sonido
            pinBuzz.value(sonido)
            time.sleep(0.2)
        BuzzerAlert = 1
#conteo exacto
def conteo_correcto():
    actuar_motores(0)
    change_state_machine(3)
#si se cuentan de mas
def conteo_incorrecto():
    actuar_motores(0)
    change_state_machine(4)
#Terminar conteo
def finalizar():
    global totalCount, objetiveCount, StateMachineSelected, Texts, CiclosUso, PiezasAbsolutas, MantenimientosAplicados
    if(StateMachineSelected == 1):
        if(totalCount == objetiveCount):
            conteo_correcto()
            CiclosUso += 1
            guardar_registro(CiclosUso,PiezasAbsolutas,MantenimientosAplicados)
        elif(totalCount > objetiveCount):
            conteo_incorrecto()
            CiclosUso += 1
            guardar_registro(CiclosUso,PiezasAbsolutas,MantenimientosAplicados)
        #elif(totalCount < objetiveCount):
        #    detectar_objetos()
#Contenido en pantalla
def display_content():
    global StateMachineSelected, ConteoText, objetiveCount, ContandoText, totalCount, AjustesText, CountSelected, AlertsText, MantenimientoText
    global AvisoText
    if(StateMachineSelected == 0):
        dibujar_en_pantalla(f"{ConteoText[0]}",f"{ConteoText[1]}{objetiveCount}","",f"{ConteoText[2]}","",f"{ConteoText[3]}",f"{ConteoText[4]}","")
    elif(StateMachineSelected == 1):
        dibujar_en_pantalla(f"{ContandoText[0]}",f"{ContandoText[1]}{totalCount}{ContandoText[2]}{objetiveCount}","",
                            f"{ContandoText[3]}","",f"{ContandoText[4]}","","")
    elif(StateMachineSelected == 2):
        dibujar_en_pantalla(f"{AjustesText[0]}{objetiveCount}",f"{AjustesText[1]}{CountSelected}","",
                            f"{AjustesText[2]}{CountSelected}","",f"{AjustesText[3]}{CountSelected}","",f"{AjustesText[4]}")
    elif(StateMachineSelected == 3):
        dibujar_en_pantalla(f"{AlertsText[0]}",f"{AlertsText[1]}","",f"{AlertsText[2]}",f"{totalCount}{AlertsText[3]}","","",f"{AlertsText[7]}")
        pitido()
    elif(StateMachineSelected == 4):
        dibujar_en_pantalla(f"{AlertsText[4]}","",f"{AlertsText[5]}{totalCount}",f"{AlertsText[6]}",f"{objetiveCount}.","","",f"{AlertsText[7]}")
        pitido()
    elif(StateMachineSelected == 5):
        dibujar_en_pantalla(f"{MantenimientoText[0]}",f"{MantenimientoText[1]}",f"{MantenimientoText[2]}","",f"{AvisoText[0]}",f"{AvisoText[1]}",
                            "",f"{MantenimientoText[6]}")
#Ciclo de vida
try:
    leer_registro()
    mantenimiento_mostrar()
    while(True):
        tiempoActual = time.ticks_ms()
        if(time.ticks_diff(tiempoActual,ultimaComprobacionBoton) >= intervaloBoton):
            ultimaComprobacionBoton = tiempoActual
            for btn in Botones:
                if(btn.value() == 0):
                    botones_acciones(btn)
        finalizar()
        display_content()
except Exception as e:
    print(f"Error: {e}")
finally:
    pinSSR.value(0)
    pinBuzz.value(0)
    pinMotores.value(0)
    guardar_registro(CiclosUso,PiezasAbsolutas,MantenimientosAplicados)
    oled.fill(0)
    oled.show()
