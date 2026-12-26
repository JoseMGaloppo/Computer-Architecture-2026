# TP1: ALU en FPGA

## 1. Objetivo

Diseñar una ALU parametrizable en Verilog, verificarla por simulación e implementarla en una placa Basys 3 con 8 bits de ancho de datos.

**Entorno:** Basys 3 (`xc7a35tcpg236-1`), reloj de 100 MHz y Vivado 2024.1.

## 2. Arquitectura

La placa tiene un solo grupo de 8 switches para cargar los dos operandos y la operación. Cada botón guarda el valor de los switches en un registro distinto.

```mermaid
flowchart LR
    SW["Switches<br/>data_sw 7:0"] --> RA["Registro A"]
    SW --> RB["Registro B"]
    SW --> RO["Registro de operación"]
    BL["btnL"] --> D1["debounce"] -->|"carga"| RA
    BR["btnR"] --> D2["debounce"] -->|"carga"| RB
    BU["btnU"] --> D3["debounce"] -->|"carga"| RO
    BC["btnC"] --> D4["debounce"] -->|"reset"| RST["A, B y operación en 0"]
    RA --> ALU["alu"]
    RB --> ALU
    RO --> ALU
    ALU -->|"Result"| L["led 7:0"]
    ALU -->|"Zero"| Z["led_zero"]
```

| Módulo | Archivo | Función |
|---|---|---|
| `alu` | [alu.v](ALU_TP1.srcs/sources_1/new/alu.v) | Lógica combinacional de la ALU, con ancho `WIDTH` configurable |
| `debounce` | [debounce.v](ALU_TP1.srcs/sources_1/new/debounce.v) | Filtra el rebote de un botón y entrega un pulso de un ciclo |
| `basys3_alu_top` | [basys3_alu_top.v](ALU_TP1.srcs/sources_1/new/basys3_alu_top.v) | Conecta la ALU con los registros y la placa |

## 3. Operaciones

| Operación | Código | Descripción |
|---|:---:|---|
| ADD | `100000` | Suma |
| SUB | `100010` | Resta |
| AND | `100100` | AND bit a bit |
| OR | `100101` | OR bit a bit |
| XOR | `100110` | XOR bit a bit |
| NOR | `100111` | NOR bit a bit |
| SRA | `000011` | Desplazamiento aritmético a la derecha |
| SRL | `000010` | Desplazamiento lógico a la derecha |

Cualquier otro código da resultado cero. La salida `Zero` vale 1 cuando el resultado es cero.

## 4. Decisiones de diseño

### 4.1. Desplazamiento aritmético

SRL completa con ceros los bits que quedan libres. SRA debe copiar el bit de signo, para que un número negativo siga siendo negativo:

| Operación | Entrada | Resultado |
|---|:---:|:---:|
| SRL de 1 posición | `10000000` | `01000000` |
| SRA de 1 posición | `10000000` (-128) | `11000000` (-64) |

En Verilog, `>>>` solo copia el signo si el operando es `signed`. Las entradas de la ALU no tienen signo, así que se usa una señal interna `As`, declarada `wire signed`, que contiene el mismo valor que A.

### 4.2. Antirrebote

Un botón mecánico cambia varias veces de valor al presionarlo. Cada módulo `debounce`:

1. Sincroniza la entrada con dos flip-flops, para evitar metaestabilidad.
2. Acepta el cambio solo si la señal se mantiene estable durante 200 000 ciclos (2 ms).
3. Entrega un único pulso de un ciclo por cada pulsación.

### 4.3. Bus compartido

Cargar los tres valores con los mismos switches reduce los pines necesarios. El diseño completo usa 22: 8 switches, 4 botones, 9 LEDs y el reloj.

## 5. Uso en la placa

| Elemento | Pin | Función |
|---|:---:|---|
| SW7 a SW0 | W13, W14, V15, W15, W17, W16, V16, V17 | Valor a cargar |
| btnL | W19 | Guarda los switches en A |
| btnR | T17 | Guarda los switches en B |
| btnU | T18 | Guarda SW5 a SW0 como operación |
| btnC | U18 | Reinicia los tres registros |
| LD7 a LD0 | V14, U14, U15, W18, V19, U19, E19, U16 | Resultado |
| LD8 | V13 | Bandera `Zero` |

Se cargan A, B y la operación. El resultado aparece enseguida en los LEDs porque la ALU es combinacional.

## 6. Simulación

[alu_tb.v](ALU_TP1.srcs/sim_1/new/alu_tb.v) compara automáticamente la salida de la ALU con el valor esperado.

| Grupo | Casos |
|---|---:|
| Pruebas dirigidas de las 8 operaciones | 20 |
| Casos límite (desbordes, todos unos) | 6 |
| Código de operación inválido | 1 |
| Pruebas aleatorias | 100 |
| **Total** | **127, todas correctas** |

## 7. Esquemáticos

**Diseño completo.** Se ven los cuatro antirrebotes, los tres registros y la ALU ([versión en PDF](docs/esquematico-top.pdf)).

![Esquemático del diseño completo](docs/esquematico-top.png)

**Interior de la ALU.** Todas las operaciones se calculan en paralelo y un multiplexor elige el resultado según `ALUop`. NOR reutiliza la salida de la compuerta OR.

![Esquemático interno de la ALU](docs/esquematico-alu.jpg)

## 8. Resultados de implementación

Datos de los reportes de Vivado posteriores al ruteo.

| Recurso | Usado | Disponible | % |
|---|---:|---:|---:|
| LUTs | 94 | 20 800 | 0,45 |
| Flip-flops | 114 | 41 600 | 0,27 |
| Pines de E/S | 22 | 106 | 20,75 |
| Block RAM / DSP | 0 | 50 / 90 | 0 |

![Resumen de timing](docs/timing.png)

- **Setup:** el peor margen (WNS) es de 5,300 ns y no hay violaciones en los 204 endpoints. El diseño cumple con el reloj de 100 MHz.
- **Hold:** el peor margen (WHS) es de 0,231 ns, también sin violaciones.
- **Camino crítico:** está en el contador de `debounce`, no en la ALU. Tiene 4,216 ns de retardo.
- **Retardo de la ALU:** el camino del registro A a `led_zero` tarda 12,701 ns, incluida la salida al pin. No figura en el WNS porque termina en un LED y no en un registro, así que no tiene restricción de tiempo. No afecta el uso, porque los LEDs los lee una persona.
- **Potencia estimada:** 0,077 W, casi toda estática (0,072 W).

## 9. Conclusiones

- La ALU pasó las 127 pruebas y cumple los tiempos a 100 MHz.
- Declarar la señal como `signed` es indispensable para que SRA conserve el signo.
- El ancho parametrizable permitió reutilizar el módulo en el [TP2](../UART_TP2/README.md) y será la base de la ALU de 32 bits del [trabajo final](../TP_FINAL/README.md).

El informe original está en [Informe_TP1_entregado.pdf](docs/Informe_TP1_entregado.pdf).
