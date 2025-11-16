from random import choice


MOVER_ARRIBA = 1
MOVER_IZQUIERDA = 2
MOVER_DERECHA = 3
MOVER_ABAJO = 4

def mover(
    x: int, y: int,
    pared_arriba: bool,
    pared_izquierda: bool,
    pared_derecha: bool,
    pared_abajo: bool,
    salida_x: int,
    salida_y: int
    ) -> int:
    return choice([MOVER_ARRIBA, MOVER_ABAJO,MOVER_DERECHA, MOVER_IZQUIERDA])