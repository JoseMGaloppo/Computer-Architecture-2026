# Trabajo final: pipeline RISC-V

Procesador RISC-V de 32 bits segmentado en 5 etapas, implementado en una Basys 3. Se programa, se ejecuta y se inspecciona desde la PC por UART.

**Estado:** en planificación. Fecha límite: 5 de febrero de 2027.

- [Planificación y forma de trabajo](docs/planificacion.md)
- [Decisiones de diseño](docs/decisiones.md)

## 1. Qué hay que entregar

1. Un **pipeline** de 5 etapas que ejecute las 32 instrucciones pedidas y resuelva los riesgos.
2. Una **Debug Unit** que cargue programas, controle la ejecución y envíe el estado interno por UART.
3. Un **programa para la PC** que ensamble el código, lo cargue y muestre los datos.
4. Un **informe** con las decisiones tomadas, su justificación y las respuestas a las preguntas de la consigna.

## 2. Arquitectura propuesta

```mermaid
flowchart TB
    subgraph PC["PC"]
        ASM["Ensamblador"] --> CLI["Cliente serie"]
        TUI["Interfaz"] <--> CLI
    end
    subgraph FPGA["Basys 3"]
        UART["UART<br/>(base TP2)"] <--> DU["Debug Unit"]
        subgraph CPU["Pipeline RISC-V"]
            direction LR
            IF["IF"] --> ID["ID"] --> EX["EX<br/>(ALU base TP1)"] --> MEM["MEM"] --> WB["WB"]
        end
        DU -->|"programa, enable, reset"| CPU
        CPU -->|"registros, latches, memoria"| DU
    end
    CLI <-->|"USB-UART"| UART
```

| Etapa | Qué hace | Módulos |
|---|---|---|
| **IF** | Busca la instrucción | PC, PC+4, memoria de programa |
| **ID** | Decodifica y lee registros | Unidad de control, banco de registros, generador de inmediatos, detección de riesgos |
| **EX** | Opera y resuelve saltos | ALU, control de la ALU, forwarding, unidad de saltos |
| **MEM** | Lee o escribe datos | Memoria de datos, unidad de carga y almacenamiento |
| **WB** | Escribe el resultado en un registro | Multiplexor de write-back |

## 3. Instrucciones

Son 32, más una de parada.

| Tipo | Instrucciones | Cantidad |
|---|---|---:|
| R | `add` `sub` `sll` `srl` `sra` `and` `or` `xor` `slt` `sltu` | 10 |
| I, carga | `lb` `lh` `lw` `lbu` `lhu` | 5 |
| I, inmediato | `addi` `andi` `ori` `xori` `slti` `sltiu` `slli` `srli` `srai` | 9 |
| I, salto | `jalr` | 1 |
| S | `sb` `sh` `sw` | 3 |
| B | `beq` `bne` | 2 |
| J | `jal` | 1 |
| U | `lui` | 1 |
| Parada | `halt` | + 1 |

## 4. Requisitos

### Procesador

- **R1.** Cinco etapas separadas por registros de pipeline.
- **R2.** Resolver los riesgos estructurales, de datos y de control.
- **R3.** Tener una instrucción de parada. Al terminar, el pipeline debe quedar vacío.
- **R4.** No intervenir el clock en ninguna parte. La ejecución se pausa con señales de *enable*.

### Debug Unit

- **R5.** Cargar un programa por UART en la memoria de programa.
- **R6.** Reprogramar el procesador sin volver a sintetizar.
- **R7.** Modo continuo: un comando ejecuta hasta la parada y luego se envía el estado.
- **R8.** Modo paso a paso: cada comando ejecuta un ciclo de reloj y luego se envía el estado.
- **R9.** El estado incluye los 32 registros, los latches intermedios y la memoria de datos usada.

### Software

- **R10.** Traducir programas en ensamblador a código máquina.
- **R11.** Mostrar los datos y manejar la Debug Unit con una CLI, GUI o TUI. La consigna valora la creatividad.

### Análisis e informe

- **R12.** Identificar el camino crítico y analizar el skew.
- **R13.** Encontrar la frecuencia óptima, medirla con Vivado y aplicarla.
- **R14.** Documentar las decisiones de diseño y su porqué.

### Preguntas que hay que responder

1. Al reprogramar, ¿es necesario vaciar la memoria de datos?
2. ¿Y los registros?
3. ¿Se necesita vaciar el pipeline?
4. ¿Y la memoria de programa?
5. ¿Qué sucede si en la memoria no hay una instrucción de parada?
6. ¿Cuál es el camino crítico del sistema?
7. ¿Ese camino genera skew? ¿Qué consecuencias tiene?

## 5. Puntos de la consigna a tener en cuenta

- **`jal` está mal explicada.** La consigna dice que salta a la dirección guardada en `rd`. En RISC-V salta a `PC + inmediato` y guarda `PC + 4` en `rd`. Se implementa según la especificación.
- **El procesador es de 32 bits.** Uno de los ejemplos muestra `ld`, que es de 64 bits, pero no figura en la lista de instrucciones a implementar.
- **El formato de `beq` tiene una errata.** La figura muestra `rs1` dos veces; el campo de los bits 24 a 20 es `rs2`.
- **"Latches" son los registros de pipeline.** Se implementan con flip-flops, no con latches.
- **"Memoria de datos usada" es ambiguo.** Hay que definir qué se considera usado (ver [decisiones](docs/decisiones.md)).
- **El camino crítico no genera el skew.** El camino crítico limita la frecuencia. El skew es la diferencia de llegada del reloj entre dos flip-flops y depende de su distribución. Conviene explicar esa relación en el informe.

La consigna no indica el formato del informe; hay que consultarlo con la cátedra.

## 6. Qué se reutiliza

| Origen | Módulo | Cambios necesarios |
|---|---|---|
| [TP1](../ALU_TP1/README.md) | `alu` | Pasar a 32 bits, agregar `sll`, `slt` y `sltu`, y usar solo los 5 bits bajos de B al desplazar |
| [TP2](../UART_TP2/README.md) | `uart_rx`, `uart_tx`, `baud_rate_generator` | Sincronizar la entrada y subir la velocidad |
| [TP2](../UART_TP2/README.md) | Script de Python | Tomar como referencia para la comunicación serie |

## 7. Bibliografía

- [Instrucciones RISC-V](https://msyksphinz-self.github.io/riscv-isadoc/), referencia indicada por la cátedra
- D. Patterson y J. Hennessy, *Computer Organization and Design, RISC-V Edition*
