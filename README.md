# Arquitectura de Computadoras 2026

Trabajos prácticos de la materia, desarrollados en Verilog sobre una placa **Digilent Basys 3** (FPGA Artix-7 `xc7a35tcpg236-1`) con **Vivado 2024.1**.

| Trabajo | Qué es | Estado |
|---|---|---|
| [TP1: ALU](ALU_TP1/README.md) | ALU de 8 bits manejada con switches, botones y LEDs | Terminado |
| [TP2: UART](UART_TP2/README.md) | UART conectada a la ALU, manejada desde la PC | Terminado |
| [Trabajo final: pipeline RISC-V](TP_FINAL/README.md) | Procesador segmentado de 5 etapas con Debug Unit por UART | En planificación |

Cada trabajo se apoya en el anterior:

```mermaid
flowchart LR
    TP1["TP1<br/>ALU"] -->|"se reutiliza"| TP2["TP2<br/>UART + ALU"]
    TP1 -->|"pasa a 32 bits"| TF["Trabajo final<br/>Pipeline RISC-V"]
    TP2 -->|"base de la Debug Unit"| TF
```

## Estructura del repositorio

```text
.
├── ALU_TP1/
│   ├── README.md          Informe del TP1
│   ├── docs/              Esquemáticos, timing e informe entregado
│   ├── ALU_TP1.srcs/      Fuentes, testbench y constraints
│   └── ALU_TP1.xpr        Proyecto de Vivado
├── UART_TP2/
│   ├── README.md          Informe del TP2
│   ├── scripts/           Consola en Python para la PC
│   ├── UART_TP2.srcs/     Fuentes, testbench y constraints
│   └── UART_TP2.xpr       Proyecto de Vivado
└── TP_FINAL/
    ├── README.md          Requisitos y arquitectura
    └── docs/              Planificación y decisiones de diseño
```

> El proyecto del TP2 usa el archivo `alu.v` del TP1. Hay que clonar el repositorio completo y no mover esas carpetas.

## Cómo abrir un proyecto

1. Clonar el repositorio.

   ```bash
   git clone git@github.com:JoseMGaloppo/Computer-Architecture-2026.git
   ```

2. Abrir el archivo `.xpr` del trabajo con Vivado 2024.1.
3. Ejecutar **Generate Bitstream**. Vivado vuelve a crear las carpetas `.runs`, `.cache`, `.sim` y `.hw`.
4. Conectar la placa y programarla desde **Hardware Manager**.

Los archivos que genera Vivado no se versionan (ver [.gitignore](.gitignore)). Solo se suben fuentes, constraints, proyectos, scripts y documentación.

## Integrantes

- José María Galoppo ([@JoseMGaloppo](https://github.com/JoseMGaloppo))
- Mariano ([@lmarian0](https://github.com/lmarian0))
