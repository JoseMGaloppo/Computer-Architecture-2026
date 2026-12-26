# TP2: UART conectada a la ALU

## 1. Objetivo

Diseñar una UART en Verilog y usarla para manejar la [ALU del TP1](../ALU_TP1/README.md) desde una PC. La PC envía dos operandos y una operación; la FPGA calcula y devuelve el resultado.

**Entorno:** Basys 3 (`xc7a35tcpg236-1`), reloj de 100 MHz, Vivado 2024.1 y Python 3 con `pyserial`.

## 2. Arquitectura

```mermaid
flowchart LR
    PC["PC<br/>uart_alu_interface.py"]
    subgraph FPGA["uart_alu_system_top"]
        BG["baud_rate_generator"]
        RX["uart_rx"]
        IRX["rx_alu_interface"]
        ALU["alu<br/>(TP1)"]
        ITX["alu_tx_interface"]
        TX["uart_tx"]
        LED["Registro de LEDs"]
    end
    PC -->|"rx_pin"| RX
    BG -.->|"s_tick"| RX
    BG -.->|"s_tick"| TX
    RX -->|"dato, rx_done_tick"| IRX
    IRX -->|"A, B, ALUop"| ALU
    IRX -->|"calc_done_tick"| ITX
    ALU -->|"Result"| ITX
    ALU -->|"Result"| LED
    ITX -->|"dato, tx_start_tick"| TX
    TX -->|"tx_pin"| PC
```

| Módulo | Archivo | Función |
|---|---|---|
| `baud_rate_generator` | [baud_gen.v](UART_TP2.srcs/sources_1/new/baud_gen.v) | Genera `s_tick`, un pulso a 16 veces la velocidad de la línea |
| `uart_rx` | [RX_mod.v](UART_TP2.srcs/sources_1/new/RX_mod.v) | Convierte la trama serie en un byte |
| `rx_alu_interface` | [int_rx.v](UART_TP2.srcs/sources_1/new/int_rx.v) | Guarda los tres bytes recibidos como A, B y operación |
| `alu` | [alu.v](../ALU_TP1/ALU_TP1.srcs/sources_1/new/alu.v) | Calcula el resultado; es el módulo del TP1 sin cambios |
| `alu_tx_interface` | [int_tx.v](UART_TP2.srcs/sources_1/new/int_tx.v) | Captura el resultado e inicia la transmisión |
| `uart_tx` | [TX_mod.v](UART_TP2.srcs/sources_1/new/TX_mod.v) | Convierte el byte en una trama serie |
| `uart_alu_system_top` | [top_UART.v](UART_TP2.srcs/sources_1/new/top_UART.v) | Conecta todo y muestra el último resultado en los LEDs |

## 3. Protocolo

La línea trabaja a **9600 baudios, 8 bits de datos, sin paridad y 1 bit de stop (8N1)**. El bit menos significativo viaja primero.

Cada operación son tres bytes de ida y uno de vuelta:

```mermaid
sequenceDiagram
    participant PC
    participant FPGA
    PC->>FPGA: Byte 1: operando A
    PC->>FPGA: Byte 2: operando B
    PC->>FPGA: Byte 3: código de operación
    Note over FPGA: Calcula y guarda<br/>el resultado en los LEDs
    FPGA->>PC: Byte 4: resultado
```

Cada trama ocupa 10 bits (start, 8 de datos y stop), es decir, 1,04 ms. Una operación completa ocupa unos 4,2 ms de línea.

| Símbolo en la consola | Operación | Código |
|:---:|---|:---:|
| `+` | ADD | `0x20` |
| `-` | SUB | `0x22` |
| `&` | AND | `0x24` |
| `\|` | OR | `0x25` |
| `^` | XOR | `0x26` |
| `~` | NOR | `0x27` |
| `>` | SRA | `0x03` |
| `}` | SRL | `0x02` |

## 4. Decisiones de diseño

### 4.1. Generación de la velocidad

El receptor no comparte reloj con la PC, así que muestrea la línea 16 veces por bit para ubicar el centro de cada uno. El divisor necesario es:

$$M = \frac{100\,000\,000}{16 \times 9600} = 651{,}04 \approx 651$$

Con `M = 651` la velocidad real es de 9600,6 baudios, un error menor al 0,01 %.

El generador produce un **pulso de habilitación** y no un reloj nuevo. Todos los registros usan el mismo reloj de 100 MHz, lo que evita cruces entre dominios de reloj dentro del diseño.

### 4.2. Receptor

```mermaid
stateDiagram-v2
    direction LR
    [*] --> IDLE
    IDLE --> START: rx_in = 0
    START --> DATA: 8 ticks (centro del bit de start)
    DATA --> DATA: lee un bit cada 16 ticks
    DATA --> STOP: 8 bits leídos
    STOP --> IDLE: 16 ticks, pulso rx_done_tick
```

Espera 8 ticks para llegar al centro del bit de start. Desde ahí avanza de a 16 ticks, por lo que siempre lee en el centro de cada bit, donde la señal es más estable.

### 4.3. Transmisor

```mermaid
stateDiagram-v2
    direction LR
    [*] --> IDLE
    IDLE --> START: tx_start_tick (captura el dato)
    START --> DATA: 16 ticks con la línea en 0
    DATA --> DATA: envía un bit cada 16 ticks
    DATA --> STOP: 8 bits enviados
    STOP --> IDLE: 16 ticks en 1, pulso tx_done_tick
```

La salida `tx_out` sale de un registro para que la línea no tenga glitches.

### 4.4. Interfaz con la ALU

`rx_alu_interface` usa un contador para saber si el byte que llega es A, B u operación. Un ciclo después del tercer byte activa `calc_done_tick`. En ese momento `alu_tx_interface` copia el resultado en un registro, de modo que el dato transmitido no cambia aunque lleguen bytes nuevos.

## 5. Pines

| Señal | Pin | Uso |
|---|:---:|---|
| `clk` | W5 | Reloj de 100 MHz |
| `reset` | U18 | Botón central, activo en alto |
| `rx_pin` | B18 | Datos de la PC a la FPGA |
| `tx_pin` | A18 | Datos de la FPGA a la PC |
| `led[7:0]` | V14, U14, U15, W18, V19, U19, E19, U16 | Último resultado, de `led[7]` a `led[0]` |

## 6. Resultados de implementación

Datos de los reportes de Vivado posteriores al ruteo.

| Recurso | Usado | Disponible | % |
|---|---:|---:|---:|
| LUTs | 121 | 20 800 | 0,58 |
| Flip-flops | 92 | 41 600 | 0,22 |
| Pines de E/S | 12 | 106 | 11,32 |
| Block RAM / DSP | 0 | 50 / 90 | 0 |

| Timing a 100 MHz | Valor |
|---|---:|
| Peor margen de setup (WNS) | 4,794 ns |
| Peor margen de hold (WHS) | 0,160 ns |
| Endpoints con violaciones | 0 de 166 |

El **camino crítico** va del registro del operando B al registro del resultado, pasando por la ALU. Tiene 5,068 ns de retardo y 5 niveles de lógica. La potencia estimada es de 0,077 W, casi toda estática (0,072 W).

## 7. Uso

1. Programar la placa con el bitstream de `UART_TP2.xpr`.
2. Instalar la dependencia de Python:

   ```bash
   pip install pyserial
   ```

3. Ajustar `PORT` en [uart_alu_interface.py](scripts/uart_alu_interface.py) con el puerto de la placa.
4. Desde la carpeta `UART_TP2`, ejecutar la consola:

   ```bash
   python scripts/uart_alu_interface.py
   ```

5. Escribir operaciones con el formato `A OP B`, por ejemplo `5 + 3` o `-4 > 1`. Acepta enteros de -128 a 255; `salir` termina el programa.

## 8. Simulación

[testbench.v](UART_TP2.srcs/sim_1/new/testbench.v) simula la PC a nivel de bits. Envía una operación completa, espera la respuesta y la compara.

| Prueba | Entrada | Resultado esperado |
|---|---|:---:|
| ADD | 15 + 25 | 40 |
| XOR | `0xAA` ^ `0x55` | `0xFF` |

**Problema conocido:** la simulación se queda esperando en la primera prueba. La causa está en el testbench, no en la UART:

- Genera un reloj de 50 MHz (`CLK_PERIOD = 20`) aunque el diseño se configura para 100 MHz.
- Empieza a escuchar la respuesta después de que la FPGA comenzó a enviarla.

Con el período en 10 ns y la recepción en paralelo con el envío, las dos pruebas dan el resultado esperado.

## 9. Conclusiones

- Usar pulsos de habilitación permite trabajar a baja velocidad sin crear relojes adicionales. El trabajo final exige ese mismo criterio.
- Muestrear en el centro del bit hace que la recepción tolere pequeñas diferencias de velocidad entre la PC y la FPGA.
- La ALU parametrizable del TP1 se reutilizó sin modificarla.

**Mejoras para el trabajo final:** agregar un sincronizador de dos flip-flops en `rx_pin`, que es una entrada asíncrona, y subir la velocidad para transmitir más datos.
