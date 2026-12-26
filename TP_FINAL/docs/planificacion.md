# Planificación del trabajo final

## 1. Milestones

El detalle y el estado de cada tarea están en las [Issues](https://github.com/JoseMGaloppo/Computer-Architecture-2026/issues) y los [milestones](https://github.com/JoseMGaloppo/Computer-Architecture-2026/milestones) de GitHub.

| Milestone | Se alcanza cuando |
|---|---|
| **M0. Diseño y preparación** | El diagrama, el protocolo y las decisiones están acordados, y cualquiera de los dos puede correr los tests |
| **M1. Módulos base** | Cada módulo tiene su testbench y todos pasan |
| **M2. Pipeline completo** | Las 32 instrucciones y `halt` funcionan en simulación, con riesgos incluidos |
| **M3. Debug Unit** | En simulación, por UART se carga un programa, se ejecuta en ambos modos y se recibe el estado |
| **M4. Software en la PC** | Desde la interfaz se escribe, carga, ejecuta e inspecciona un programa |
| **M5. Integración y entrega** | El sistema funciona en la placa a su frecuencia óptima y el informe está terminado |

M0 va primero. Después las dos líneas de trabajo avanzan en paralelo hasta la integración:

```mermaid
flowchart LR
    M0["M0<br/>Diseño<br/>(ambos)"]
    subgraph J["José"]
        J1["M1<br/>PC, control, ALU, saltos"] --> J2["M2<br/>Pipeline y riesgos"] --> J3["M4<br/>Cliente serie e interfaz"]
    end
    subgraph M["Mariano"]
        R1["M1<br/>Registros y memorias"] --> R2["M2<br/>Ensamblador y programas de prueba"] --> R3["M3<br/>UART y Debug Unit"]
    end
    M5["M5<br/>Placa e informe<br/>(ambos)"]
    M0 --> J1
    M0 --> R1
    R1 --> J2
    J2 --> R3
    J3 --> M5
    R3 --> M5
```

## 2. División de tareas

| | José | Mariano |
|---|---|---|
| **Responsabilidad** | Cómo se ejecuta una instrucción | Dónde están los datos y cómo se accede a ellos |
| **Hardware** | PC, control, ALU, saltos, latches, riesgos, `halt` | Registros, memorias, UART, Debug Unit |
| **Software** | Cliente serie e interfaz | Ensamblador y programas de prueba |
| **Integración** | Frecuencia óptima | Módulo superior de la placa |

**Por qué así:** la Debug Unit lee los registros y las memorias, por lo que conviene que una sola persona defina ambos lados de esa conexión. Cada uno tiene, además, una parte de hardware y una de software.

**Punto de encuentro:** Mariano escribe el ensamblador que prueba el pipeline de José, y José escribe el software que usa la Debug Unit de Mariano. Así, cada parte la prueba también quien no la escribió.

El diseño, las pruebas en la placa y el informe se hacen entre los dos.

## 3. Forma de trabajo

### Ciclo de una Issue

```mermaid
flowchart LR
    A["Pendiente"] --> B["En curso<br/>rama propia"] --> C["En revisión<br/>pull request"] --> D["Terminada<br/>merge a main"]
    C -->|"cambios pedidos"| B
```

1. Elegir una Issue propia cuyas dependencias estén cerradas y moverla a **En curso**.
2. Crear una rama desde `main` actualizado.

   ```bash
   git switch main
   git pull
   git switch -c 8-alu-32-bits
   ```

3. Hacer commits chicos y subir la rama aunque no esté terminada.
4. Abrir un pull request que incluya `Closes #8` en la descripción. La Issue se cierra sola al hacer el merge.
5. El otro lo revisa: lee el código, corre los tests y aprueba o pide cambios.
6. Hacer el merge y borrar la rama.

### Reglas

- **`main` siempre funciona.** Nadie sube cambios directamente a esa rama.
- **Una Issue por rama** y no más de dos en curso por persona.
- **Todo módulo entra con su testbench.**
- **Los cambios de interfaz se avisan antes.** Si cambia un puerto, un latch o el protocolo, primero se actualiza el documento en el mismo pull request.
- **Las decisiones se escriben** en [decisiones.md](decisiones.md) cuando se toman.
- **El proyecto `.xpr` lo modifica uno a la vez.** Vivado lo reescribe y es fácil tener conflictos.

### Cuándo está terminada una Issue

- Cumple los criterios escritos en la Issue.
- Pasan todos los testbenches, no solo el nuevo.
- La documentación afectada está actualizada.
- El otro integrante aprobó el pull request.

### Cómo mantenerse al día

- **Tablero de GitHub Projects** con las columnas Pendiente, En curso, En revisión y Terminada. Es la referencia del estado del trabajo.
- **Reunión semanal corta:** qué se terminó, qué sigue y qué está trabado. Si cambia el plan, se actualizan las Issues en ese momento.
- **Bloqueos:** se comentan en la Issue el mismo día, mencionando al otro.
- **Al cerrar un milestone:** los dos prueban juntos el resultado y cada uno explica su parte.

## 4. Riesgos

| Riesgo | Cómo se reduce |
|---|---|
| Los módulos no encajan al unirlos | Acordar puertos y latches en M0, antes de programar |
| La lectura sincrónica de la memoria complica stalls y flush | Dibujar esos casos en el diagrama y probarlos en el testbench de la memoria |
| La Debug Unit espera al pipeline | Probarla primero con la UART y las memorias, que no dependen de él |
| La placa muestra errores que la simulación no | Probar la conexión UART en la placa apenas funcione, sin esperar a M5 |
| Uno de los dos no puede defender la parte del otro | Revisión cruzada y explicación al cerrar cada milestone |

## 5. Fechas

**Fecha límite: 5 de febrero de 2027.**

| Milestone | Fecha límite | Días |
|---|---|---:|
| M0. Diseño y preparación | domingo 3 de enero | 8 |
| M1. Módulos base | lunes 11 de enero | 8 |
| M2. Pipeline completo | viernes 22 de enero | 11 |
| M3. Debug Unit | viernes 29 de enero | 7 |
| M4. Software en la PC | viernes 29 de enero | 7 |
| M5. Integración y entrega | viernes 5 de febrero | 7 |

M3 y M4 terminan juntos porque los hace una persona distinta. El ensamblador, la UART y el cliente serie dependen solo de M0, así que se pueden adelantar.

Si M2 se atrasa más de tres días, se revisa el plan en la reunión semanal: es el milestone del que dependen casi todos los siguientes.
