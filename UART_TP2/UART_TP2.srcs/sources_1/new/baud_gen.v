`timescale 1ns / 1ps

module baud_rate_generator
#(
    // M = 100,000,000 / (16 * 9600) = 651,041 -> Redondeamos a 651
    // N = ceil(log2(651)) = 8 bits
    parameter N = 10,
    parameter M = 651
)
(
    input  wire clk,     // Reloj maestro del sistema de la FPGA
    input  wire reset,   // Reset asincrónico (activo en alto)
    output wire s_tick   // Pulso de habilitación a 16x de la tasa de baudios
);

    // Estados
    reg [N-1:0] r_reg;
    wire [N-1:0] r_next;

    always @(posedge clk or posedge reset) begin
        if (reset)
            r_reg <= 0;
        else
            r_reg <= r_next;
    end

    // Se reinicia a 0 al alcanzar el límite de conteo (M-1)
    assign r_next = (r_reg == (M - 1)) ? 0 : r_reg + 1;

    // Genera un '1' lógico combinacional de exactamente 1 ciclo de reloj de duración
    assign s_tick = (r_reg == (M - 1));

endmodule