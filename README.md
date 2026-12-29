# Contador de Piezas (MicroPython)

Firmware en MicroPython para un contador automático de piezas con máquina de estados, control de banda transportadora/motores, pantalla OLED I2C (`SSD1306`) y registro persistente de mantenimiento preventivo.

## Archivos del repositorio

* `ContadorPiezas.py`: lógica principal, máquina de estados, interrupciones del sensor, control de salidas, menú en pantalla y registro en `Mantenimiento.txt`.
* `ssd1306.py`: driver MicroPython para pantallas OLED SSD1306 (I2C/SPI) necesario para ejecutar el proyecto.

## Hardware y pinout (GPIO)

| Componente | GPIO | Modo | Descripción |
| Display OLED SDA | `0` | I2C0 | Línea de datos del display `128x64` (`0x3C`) |
| Display OLED SCK | `1` | I2C0 | Línea de reloj del display |
| SSR Banda transportadora | `2` | `OUT` | Motor trifásico de la banda (LED amarillo) |
| Botón `Start` | `3` | `IN_PULLUP` | Iniciar / Pausar / `+` escala en ajustes |
| Botón `Reset` | `4` | `IN_PULLUP` | Reiniciar conteo / `-` escala en ajustes |
| Botón `Settings` | `5` | `IN_PULLUP` | Entrar y salir del menú de ajustes |
| Botón `Scale` | `6` | `IN_PULLUP` | Cambiar escala (`1`, `10`, `100`) / Confirmar alertas |
| Motores auxiliares | `7` | `OUT` | Motor de vibraciones y molino (LED azul) |
| Buzzer | `8` | `OUT` | Alerta sonora al finalizar conteo o error (LED rojo) |
| Sensor óptico | `9` | `IN_PULLUP` | Fototransistor (interrupción por flanco descendente `IRQ_FALLING`) |

## Máquina de estados

1. **Idle (`0`):** muestra el objetivo actual y espera `Start` o `Settings`.
2. **Counting (`1`):** activa los motores (`GPIO 2` y `GPIO 7`), cuenta piezas por interrupción con antirrebote de `5 ms` y muestra el progreso (`Llevo X de Y`).
3. **Settings (`2`):** permite ajustar el objetivo con `Start` (`+`) y `Reset` (`-`) usando la escala seleccionada con `Scale` (`1`, `10` o `100`), hasta un límite de `1,000,000`.
4. **Done (`3`):** se activa cuando `totalCount == objetiveCount`, apaga motores, emite 3 pitidos (6 transiciones) y guarda el ciclo en `Mantenimiento.txt`.
5. **Error (`4`):** se activa si `totalCount > objetiveCount`, apaga motores, alerta en pantalla y emite pitidos.
6. **Mantenimiento (`5`):** sugiere lubricación de motores (al superar `100` ciclos) o limpieza de banda y sensor (al superar `1,000` piezas absolutas).

## Instalación y uso

1. Flashea el firmware de MicroPython en tu Raspberry Pi Pico / Pico Zero.
2. Sube ambos archivos (`ContadorPiezas.py` y `ssd1306.py`) a la raíz de la placa usando **Thonny** o `mpremote`.
3. Si deseas que arranque automáticamente al energizar la placa, renombra `ContadorPiezas.py` a `main.py` en la memoria de la Pico.

> **Nota:** El archivo `Mantenimiento.txt` se genera y actualiza automáticamente en la placa al ejecutar el programa por primera vez.

## Pendientes / Notas técnicas

* En `guardar_registro()`, el texto de etiqueta dice `10000 piezas`, mientras que la variable `PiezasMantenimiento` está configurada en `1000`.
* En `mantenimiento_mostrar()`, si se cumple `CiclosUso > CiclosMantenimiento` pero no `PiezasAbsolutas > PiezasMantenimiento`, el segundo bloque `else` reinicia `AvisoContext = 0`.
