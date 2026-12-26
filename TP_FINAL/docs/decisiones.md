# Decisiones de diseño

La consigna pide documentar cada decisión y su porqué. Este registro se completa a medida que se toman, y después alimenta el informe.

**Todas las decisiones de abajo son propuestas.** Hay que discutirlas entre los dos antes de empezar los módulos que dependen de ellas.

| N.º | Tema | Propuesta | Estado |
|:---:|---|---|:---:|
| D1 | Dónde se resuelven los saltos | En EX, descartando 2 instrucciones | Pendiente |
| D2 | Memorias | Block RAM con lectura sincrónica | Pendiente |
| D3 | Escritura y lectura del mismo registro | Bypass interno en el banco de registros | Pendiente |
| D4 | Instrucción de parada | `ebreak` (`0x00100073`) | Pendiente |
| D5 | Memoria de datos usada | Marcar cada palabra escrita | Pendiente |
| D6 | Velocidad de la UART | 115200 baudios | Pendiente |
| D7 | Programa sin parada | Comando de pausa desde la PC | Pendiente |

## D1. Dónde se resuelven los saltos

- **En EX:** se pierden 2 ciclos por salto tomado. Reutiliza el forwarding hacia la ALU.
- **En ID:** se pierde 1 ciclo. Necesita un comparador extra, forwarding hacia ID y más stalls, y alarga el camino de esa etapa.

**Propuesta:** en EX, porque es más simple de verificar y no carga la etapa ID.

## D2. Memorias

- **Block RAM:** es el recurso pensado para memorias, pero entrega el dato un ciclo después de recibir la dirección.
- **RAM distribuida:** la lectura es inmediata, pero consume LUTs y puede limitar la frecuencia.

**Propuesta:** Block RAM. El registro de salida de la memoria cumple la función del latch IF/ID en IF y del latch MEM/WB en MEM. Esto afecta los stalls, el flush y lo que lee la Debug Unit, así que tiene que quedar dibujado en el diagrama.

## D3. Escritura y lectura del mismo registro

Cuando WB escribe el registro que ID está leyendo, ID necesita el valor nuevo.

- **Escribir en el flanco de bajada:** es la solución clásica, pero deja medio ciclo para cada operación.
- **Bypass interno:** si coinciden las direcciones, la lectura devuelve el dato que se está escribiendo.

**Propuesta:** bypass interno. Todo el diseño usa un solo flanco, en línea con la restricción de no intervenir el clock.

## D4. Instrucción de parada

**Propuesta:** que `halt` se traduzca a `ebreak`, una instrucción que ya existe en RISC-V y no ocupa códigos de otra.

La parada debe tener efecto al llegar a WB. Si actuara antes, un `halt` buscado después de un salto tomado detendría el procesador por error.

## D5. Memoria de datos usada

- **Enviar todo:** es simple, pero lento en el modo paso a paso.
- **Enviar un rango pedido por la PC:** es flexible, pero obliga a conocer las direcciones.
- **Marcar las palabras escritas:** se envía solo lo que el programa modificó, con su dirección.

**Propuesta:** marcar cada palabra escrita con un bit, que se borra al cargar un programa.

## D6. Velocidad de la UART

Los 32 registros ocupan 128 bytes. Con unos 60 bytes estimados de latches, cada paso envía cerca de 190 bytes, sin contar la memoria de datos.

| Velocidad | Tiempo por paso |
|---:|---:|
| 9600 | 0,20 s |
| 115200 | 0,016 s |

**Propuesta:** 115200 baudios. Con reloj de 100 MHz el divisor es 54 y el error, 0,5 %. Hay que recalcularlo si cambia la frecuencia del sistema.

## D7. Programa sin parada

Si falta `halt`, el procesador sigue buscando instrucciones más allá del programa y la PC queda esperando.

**Propuesta:** agregar un comando de pausa que funcione durante la ejecución continua. Además, el ensamblador avisa si el programa no contiene `halt`.

## Plantilla

```markdown
## DN. Título

- **Opción A:** ventajas y desventajas.
- **Opción B:** ventajas y desventajas.

**Decisión:** qué se eligió y por qué.
**Fecha:** AAAA-MM-DD
```
