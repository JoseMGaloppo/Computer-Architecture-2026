import serial

# ==============================================================================
# Parámetros del Enlace
# ==============================================================================
PORT = 'COM11'  # Cambiar a 'COM3', 'COM4', etc. si estás en Windows
BAUD_RATE = 9600

# Rango de operandos: 8 bits. Se aceptan valores con signo (-128..127)
# y también sin signo (128..255), que es el mismo byte en el hardware.
MIN_VAL = -128
MAX_VAL = 255

# ==============================================================================
# Diccionario de Traducción Lógica (ASCII -> Opcode)
# ==============================================================================
OP_MAP = {
    '+': 0x20,  # ADD: 6'b100000
    '-': 0x22,  # SUB: 6'b100010
    '&': 0x24,  # AND: 6'b100100
    '|': 0x25,  # OR : 6'b100101
    '^': 0x26,  # XOR: 6'b100110
    '>': 0x03,  # SRA: 6'b000011 (Shift aritmético a derecha)
    '}': 0x02,  # SRL: 6'b000010 (Shift lógico a derecha)
    '~': 0x27   # NOR: 6'b100111
}


# ==============================================================================
# Utilidades de conversión / formato
# ==============================================================================
def a_byte(n):
    """Convierte un entero (posiblemente negativo) a su byte en complemento a 2."""
    return n & 0xFF


def a_signed(b):
    """Interpreta un byte (0..255) como entero con signo en complemento a 2."""
    return b - 256 if b & 0x80 else b


def bin8(b):
    """Binario de 8 bits separado en nibbles: 1111 1101"""
    s = f"{b:08b}"
    return f"{s[:4]} {s[4:]}"


def formatear(b):
    """Muestra un byte en decimal (signed/unsigned), hexa y binario."""
    return (f"dec: {a_signed(b):>4} (signed) / {b:>3} (unsigned)"
            f" | hex: 0x{b:02X} | bin: {bin8(b)}")


def parsear_operando(txt, nombre):
    """Convierte el texto a entero y valida el rango de 8 bits."""
    try:
        val = int(txt)
    except ValueError:
        raise ValueError(f"El operando {nombre} ('{txt}') no es un número entero.")
    if not (MIN_VAL <= val <= MAX_VAL):
        raise ValueError(
            f"El operando {nombre} ({val}) está fuera de rango "
            f"({MIN_VAL} a {MAX_VAL})."
        )
    return val


# ==============================================================================
# Envío de la operación
# ==============================================================================
def enviar_operacion(a_str, b_str, op_char):
    try:
        a_val = parsear_operando(a_str, "A")
        b_val = parsear_operando(b_str, "B")
    except ValueError as e:
        print(f"[-] Error: {e}")
        return

    if op_char not in OP_MAP:
        print(f"[-] Error: Operación '{op_char}' no soportada por el hardware.")
        return

    op_val = OP_MAP[op_char]
    a_b = a_byte(a_val)
    b_b = a_byte(b_val)

    try:
        # Se abre el puerto. Al salir de este bloque, se cierra automáticamente.
        with serial.Serial(PORT, BAUD_RATE, timeout=2.0) as ser:
            ser.reset_input_buffer()
            ser.reset_output_buffer()

            # Ensamblamos la trama secuencial (operandos en complemento a 2)
            trama = bytes([a_b, b_b, op_val])
            print("[*] Transmitiendo:")
            print(f"    A : {formatear(a_b)}")
            print(f"    B : {formatear(b_b)}")
            print(f"    OP: '{op_char}' | hex: 0x{op_val:02X} | bin: {op_val:06b}")

            # Escribimos al puerto físico
            ser.write(trama)
            ser.flush()

            # Nos quedamos esperando 1 byte del módulo TX de la FPGA
            respuesta = ser.read(1)

            if respuesta:
                resultado = respuesta[0]
                print("[+] RX Exitoso:")
                print(f"    R : {formatear(resultado)}")
            else:
                print("[-] Timeout: El hardware no respondió.")

    except serial.SerialException as e:
        print(f"[!] Falla en la capa física serial: {e}")


if __name__ == "__main__":
    print("=========================================")
    print("  CONSOLA INTERACTIVA UART - ALU")
    print("=========================================")
    print("Operadores: +, -, &, |, ^, >, }, ~")
    print(f"Operandos: enteros de {MIN_VAL} a {MAX_VAL} (8 bits, negativos en C2)")
    print("Sintaxis de ejemplo: 5 + 3   |   -4 > 1   |   5 - -3")
    print("Escribe 'salir' para apagar la consola.\n")

    while True:
        entrada = input(">>> Ingrese cálculo: ").strip()

        if entrada.lower() == 'salir':
            print("Cerrando la sesión serial...")
            break

        partes = entrada.split()
        if len(partes) != 3:
            print("[-] Sintaxis inválida. Formato: A OP B (ej: 4 & 2, -8 > 1)")
            continue

        enviar_operacion(partes[0], partes[2], partes[1])
        print("-" * 70)