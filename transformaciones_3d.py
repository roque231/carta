import math
import os
import sys
from typing import List, Tuple

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

vertices: List[float] = []
vertices_originales: List[float] = []
Segment = Tuple[float, float, float, float, float, float]
Point3D = Tuple[float, float, float]

HORIZONTAL_AXIS = "X"
VERTICAL_AXIS = "Y"
DEPTH_AXIS = "Z"
PIXELS_PER_UNIT = 10.0
MIN_SCALE = 0.1
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 700

vista_plano = 0
PLANO_NOMBRES = ["YZ (Oblicuo Inverso)", "Isométrico", "Lateral Oblicuo"]

figura_actual = "cubo"
FIGURAS = {
    "cubo": "texto1.txt",
    "cilindro": "texto2.txt",
    "cono": "texto3.txt",
}

operacion_actual = 0
TRANSFORMACIONES = [
    "Mostrar",
    "Traslación",
    "Escalamiento",
    "Escala por Punto Fijo",
    "Rotación en Z",
    "Rotación en X",
    "Rotación en Y",
    "Rotación por Punto Fijo en Z",
    "Rotación por Punto Fijo en X",
    "Rotación por Punto Fijo en Y",
    "Reflexión en X (Plano YZ)",
    "Reflexión en Y (Plano XZ)",
    "Reflexión en Z (Plano XY)",
    "Reflexión en Origen (XYZ)",
    "Sesgado en X (sh_y, sh_z)",
    "Sesgado en Y (sh_x, sh_z)",
    "Sesgado en Z (sh_x, sh_y)",
]
parametros = [0.0, 0.0, 0.0]
editing_param_index = -1
param_inputs = ["0.0", "0.0", "0.0"]

show_figura_window = False
show_transform_window = False
show_params_window = False
MAIN_WINDOW_ID = None
model_bounds = {"min": [0.0] * 3, "max": [0.0] * 3, "center": [0.0] * 3}

FIGURE_SCALE = 1.6
MAX_COORD = 130
STEP = 20
MARK_LENGTH = 5

INI_X_CENTER = 450
INI_Y_CENTER = 150
INI_YZ_X, INI_YZ_Y = INI_X_CENTER, INI_Y_CENTER
INI_ISO_X, INI_ISO_Y = INI_X_CENTER, INI_Y_CENTER
INI_LAT_X, INI_LAT_Y = INI_X_CENTER, INI_Y_CENTER
PROJ_FACTOR = 0.5

ANGLE_X_DEG = 130
ANGLE_Y_DEG = 180
ANGLE_X = math.radians(ANGLE_X_DEG)
ANGLE_Y = math.radians(ANGLE_Y_DEG)
COS_X, SIN_X = math.cos(ANGLE_X), math.sin(ANGLE_X)
COS_Y, SIN_Y = math.cos(ANGLE_Y), math.sin(ANGLE_Y)

ANGLE_OBLIQUE = math.radians(45)
COS_O, SIN_O = math.cos(ANGLE_OBLIQUE), math.sin(ANGLE_OBLIQUE)


def read_model(filename: str) -> List[Segment]:
    raise NotImplementedError("La lectura de modelos desde archivo no está implementada.")


def compute_bounds(model: List[Segment]):
    min_vals = [float("inf")] * 3
    max_vals = [float("-inf")] * 3
    center = [0.0] * 3
    return {"min": min_vals, "max": max_vals, "center": center}


def normalize_model(model: List[Segment]):
    return model, compute_bounds(model)


def project_point_yz(x, y, z):
    sx = INI_YZ_X + y * FIGURE_SCALE - x * FIGURE_SCALE * PROJ_FACTOR * COS_O
    sy = INI_YZ_Y + z * FIGURE_SCALE - x * FIGURE_SCALE * PROJ_FACTOR * SIN_O
    return sx, sy


def project_point_isometric(x, y, z):
    sx = INI_ISO_X + y * FIGURE_SCALE * COS_Y + x * FIGURE_SCALE * COS_X
    sy = INI_ISO_Y + z * FIGURE_SCALE + x * FIGURE_SCALE * SIN_X + y * FIGURE_SCALE * SIN_Y
    return sx, sy


def project_point_lateral(x, y, z):
    sx = INI_LAT_X + y * FIGURE_SCALE + x * FIGURE_SCALE * COS_O
    sy = INI_LAT_Y + z * FIGURE_SCALE + x * FIGURE_SCALE * SIN_O
    return sx, sy


def dibujar_texto(x, y, texto, color=(0.0, 0.0, 0.0)):
    glColor3f(*color)
    glRasterPos2f(x, y)
    for ch in str(texto):
        glutBitmapCharacter(GLUT_BITMAP_9_BY_15, ord(ch))


def dibujar_cuadro(x, y, w, h, color=(0.9, 0.9, 0.9)):
    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()

    glColor3f(0.2, 0.2, 0.2)
    glLineWidth(2)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()
    glLineWidth(1)


def dibujar_boton(x, y, w, h, texto, activo=False):
    if activo:
        dibujar_cuadro(x, y, w, h, (0.3, 0.5, 0.8))
        txt_color = (1, 1, 1)
    else:
        dibujar_cuadro(x, y, w, h, (0.75, 0.75, 0.75))
        txt_color = (0.0, 0.0, 0.0)

    tw = len(texto) * 9
    tx = x + (w - tw) / 2
    ty = y + (h - 15) / 2
    dibujar_texto(tx, ty, texto, txt_color)


def dibujar_ejes_yz():
    length = MAX_COORD * FIGURE_SCALE
    proj_len = length * PROJ_FACTOR
    glLineWidth(2)
    glBegin(GL_LINES)

    glColor3f(1, 0, 0)
    glVertex2f(INI_YZ_X, INI_YZ_Y)
    glVertex2f(INI_YZ_X - proj_len * COS_O, INI_YZ_Y - proj_len * SIN_O)
    glColor3f(0, 1, 0)
    glVertex2f(INI_YZ_X, INI_YZ_Y)
    glVertex2f(INI_YZ_X + length, INI_YZ_Y)
    glColor3f(1, 0, 1)
    glVertex2f(INI_YZ_X, INI_YZ_Y)
    glVertex2f(INI_YZ_X, INI_YZ_Y + length)
    glEnd()

    txt_color = (1, 1, 1)
    glColor3f(*txt_color)
    for k in range(0, MAX_COORD + 1, STEP):
        if k == 0:
            continue
        px = INI_YZ_X + k * FIGURE_SCALE
        dibujar_texto(px - 6, INI_YZ_Y - 18, str(k), txt_color)
        glBegin(GL_LINES)
        glVertex2f(px, INI_YZ_Y - MARK_LENGTH)
        glVertex2f(px, INI_YZ_Y + MARK_LENGTH)
        glEnd()
        py = INI_YZ_Y + k * FIGURE_SCALE
        dibujar_texto(INI_YZ_X - 22, py - 4, str(k), txt_color)
        glBegin(GL_LINES)
        glVertex2f(INI_YZ_X - MARK_LENGTH, py)
        glVertex2f(INI_YZ_X + MARK_LENGTH, py)
        glEnd()
        px2, py2 = project_point_yz(k, 0, 0)
        dibujar_texto(px2 - 10, py2 - 6, str(k), txt_color)
        glBegin(GL_LINES)
        glVertex2f(px2 - 2, py2 + 2)
        glVertex2f(px2 + 2, py2 - 2)
        glEnd()

    dibujar_texto(INI_YZ_X + length + 10, INI_YZ_Y, "Y", txt_color)
    dibujar_texto(INI_YZ_X - proj_len * COS_O - 22, INI_YZ_Y - proj_len * SIN_O - 12, "X", txt_color)
    dibujar_texto(INI_YZ_X - 12, INI_YZ_Y + length + 12, "Z", txt_color)


def dibujar_ejes_isometrico():
    length = MAX_COORD * FIGURE_SCALE
    glLineWidth(2)
    glBegin(GL_LINES)

    glColor3f(1, 0, 1)
    glVertex2f(INI_ISO_X, INI_ISO_Y)
    glVertex2f(INI_ISO_X, INI_ISO_Y + length)
    glColor3f(1, 0, 0)
    glVertex2f(INI_ISO_X, INI_ISO_Y)
    glVertex2f(INI_ISO_X + length * COS_X, INI_ISO_Y + length * SIN_X)
    glColor3f(0, 1, 0)
    glVertex2f(INI_ISO_X, INI_ISO_Y)
    glVertex2f(INI_ISO_X + length * COS_Y, INI_ISO_Y + length * SIN_Y)
    glEnd()

    txt_color = (1, 1, 1)
    glColor3f(*txt_color)
    for k in range(0, MAX_COORD + 1, STEP):
        if k == 0:
            continue
        py = INI_ISO_Y + k * FIGURE_SCALE
        dibujar_texto(INI_ISO_X - 22, py - 4, str(k), txt_color)
        glBegin(GL_LINES)
        glVertex2f(INI_ISO_X - MARK_LENGTH, py)
        glVertex2f(INI_ISO_X + MARK_LENGTH, py)
        glEnd()
        px, py = project_point_isometric(k, 0, 0)
        dibujar_texto(px - 8, py - 8, str(k), txt_color)
        glBegin(GL_LINES)
        glVertex2f(px - 2, py + 2)
        glVertex2f(px + 2, py - 2)
        glEnd()
        px, py = project_point_isometric(0, k, 0)
        dibujar_texto(px - 8, py - 8, str(k), txt_color)
        glBegin(GL_LINES)
        glVertex2f(px + 2, py + 2)
        glVertex2f(px - 2, py - 2)
        glEnd()

    dibujar_texto(INI_ISO_X, INI_ISO_Y + length + 10, "Z", txt_color)
    dibujar_texto(INI_ISO_X + length * COS_X + 5, INI_ISO_Y + length * SIN_X, "X", txt_color)
    dibujar_texto(INI_ISO_X + length * COS_Y + 5, INI_ISO_Y + length * SIN_Y, "Y", txt_color)


def dibujar_ejes_lateral():
    length = MAX_COORD * FIGURE_SCALE
    glLineWidth(2)
    glBegin(GL_LINES)

    glColor3f(0, 1, 0)
    glVertex2f(INI_LAT_X, INI_LAT_Y)
    glVertex2f(INI_LAT_X + length, INI_LAT_Y)
    glColor3f(1, 0, 1)
    glVertex2f(INI_LAT_X, INI_LAT_Y)
    glVertex2f(INI_LAT_X, INI_LAT_Y + length)
    glColor3f(1, 0, 0)
    x_end = INI_LAT_X + length * COS_O
    y_end = INI_LAT_Y + length * SIN_O
    glVertex2f(INI_LAT_X, INI_LAT_Y)
    glVertex2f(x_end, y_end)
    glEnd()

    txt_color = (1, 1, 1)
    glColor3f(*txt_color)
    for k in range(0, MAX_COORD + 1, STEP):
        if k == 0:
            continue
        px = INI_LAT_X + k * FIGURE_SCALE
        dibujar_texto(px - 6, INI_LAT_Y - 18, str(k), txt_color)
        glBegin(GL_LINES)
        glVertex2f(px, INI_LAT_Y - MARK_LENGTH)
        glVertex2f(px, INI_LAT_Y + MARK_LENGTH)
        glEnd()
        py = INI_LAT_Y + k * FIGURE_SCALE
        dibujar_texto(INI_LAT_X - 22, py - 4, str(k), txt_color)
        glBegin(GL_LINES)
        glVertex2f(INI_LAT_X - MARK_LENGTH, py)
        glVertex2f(INI_LAT_X + MARK_LENGTH, py)
        glEnd()
        xm = INI_LAT_X + k * FIGURE_SCALE * COS_O
        ym = INI_LAT_Y + k * FIGURE_SCALE * SIN_O
        dibujar_texto(xm - 18, ym - 1, str(k), txt_color)
        glBegin(GL_LINES)
        glVertex2f(xm - 2, ym + 2)
        glVertex2f(xm + 2, ym - 2)
        glEnd()

    dibujar_texto(INI_LAT_X + length + 5, INI_LAT_Y, "Y", txt_color)
    dibujar_texto(INI_LAT_X - 10, INI_LAT_Y + length + 10, "Z", txt_color)
    dibujar_texto(x_end + 10, y_end + 10, "X", txt_color)


def dibujar_figura():
    if not vertices:
        return

    glColor3f(0, 0, 1)
    glLineWidth(2)
    glBegin(GL_LINES)
    for i in range(0, len(vertices), 6):
        x1, y1, z1 = vertices[i : i + 3]
        x2, y2, z2 = vertices[i + 3 : i + 6]

        if vista_plano == 0:
            sx1, sy1 = project_point_yz(x1, y1, z1)
            sx2, sy2 = project_point_yz(x2, y2, z2)
        elif vista_plano == 1:
            sx1, sy1 = project_point_isometric(x1, y1, z1)
            sx2, sy2 = project_point_isometric(x2, y2, z2)
        else:
            sx1, sy1 = project_point_lateral(x1, y1, z1)
            sx2, sy2 = project_point_lateral(x2, y2, z2)

        glVertex2f(sx1, sy1)
        glVertex2f(sx2, sy2)
    glEnd()

    if vertices_originales and operacion_actual != 0:
        glColor3f(0, 1, 0)
        glLineWidth(1)
        glEnable(GL_LINE_STIPPLE)
        glLineStipple(1, 0x00FF)
        glBegin(GL_LINES)
        for i in range(0, len(vertices_originales), 6):
            x1, y1, z1 = vertices_originales[i : i + 3]
            x2, y2, z2 = vertices_originales[i + 3 : i + 6]

            if vista_plano == 0:
                sx1, sy1 = project_point_yz(x1, y1, z1)
                sx2, sy2 = project_point_yz(x2, y2, z2)
            elif vista_plano == 1:
                sx1, sy1 = project_point_isometric(x1, y1, z1)
                sx2, sy2 = project_point_isometric(x2, y2, z2)
            else:
                sx1, sy1 = project_point_lateral(x1, y1, z1)
                sx2, sy2 = project_point_lateral(x2, y2, z2)

            glVertex2f(sx1, sy1)
            glVertex2f(sx2, sy2)
        glEnd()
        glDisable(GL_LINE_STIPPLE)


def aplicar_transformacion(op: int, x: float, y: float, z: float):
    global vertices
    vertices = vertices_originales[:]

    if op == 0:
        return

    if op == 1:
        for i in range(0, len(vertices), 6):
            vertices[i] += x
            vertices[i + 1] += y
            vertices[i + 2] += z
            vertices[i + 3] += x
            vertices[i + 4] += y
            vertices[i + 5] += z

    elif op == 2:
        for i in range(0, len(vertices), 6):
            for j in range(6):
                vertices[i + j] *= x

    elif op == 3:
        pfx, pfy = y, z
        factor = x
        for i in range(0, len(vertices), 6):
            vertices[i] = pfx + (vertices[i] - pfx) * factor
            vertices[i + 1] = pfy + (vertices[i + 1] - pfy) * factor
            vertices[i + 2] *= factor
            vertices[i + 3] = pfx + (vertices[i + 3] - pfx) * factor
            vertices[i + 4] = pfy + (vertices[i + 4] - pfy) * factor
            vertices[i + 5] *= factor

    elif op == 4:
        rad = math.radians(x)
        c, s = math.cos(rad), math.sin(rad)
        for i in range(0, len(vertices), 6):
            x1, y1 = vertices[i], vertices[i + 1]
            x2, y2 = vertices[i + 3], vertices[i + 4]
            vertices[i] = x1 * c - y1 * s
            vertices[i + 1] = x1 * s + y1 * c
            vertices[i + 3] = x2 * c - y2 * s
            vertices[i + 4] = x2 * s + y2 * c

    elif op == 5:
        rad = math.radians(x)
        c, s = math.cos(rad), math.sin(rad)
        for i in range(0, len(vertices), 6):
            y1, z1 = vertices[i + 1], vertices[i + 2]
            y2, z2 = vertices[i + 4], vertices[i + 5]
            vertices[i + 1] = y1 * c - z1 * s
            vertices[i + 2] = y1 * s + z1 * c
            vertices[i + 4] = y2 * c - z2 * s
            vertices[i + 5] = y2 * s + z2 * c

    elif op == 6:
        rad = math.radians(x)
        c, s = math.cos(rad), math.sin(rad)
        for i in range(0, len(vertices), 6):
            x1, z1 = vertices[i], vertices[i + 2]
            x2, z2 = vertices[i + 3], vertices[i + 5]
            vertices[i] = x1 * c + z1 * s
            vertices[i + 2] = z1 * c - x1 * s
            vertices[i + 3] = x2 * c + z2 * s
            vertices[i + 5] = z2 * c - x2 * s

    elif op == 7:
        pfx, pfy = y, z
        rad = math.radians(x)
        c, s = math.cos(rad), math.sin(rad)
        for i in range(0, len(vertices), 6):
            x1, y1 = vertices[i], vertices[i + 1]
            x2, y2 = vertices[i + 3], vertices[i + 4]
            x_rel, y_rel = x1 - pfx, y1 - pfy
            x_rot = x_rel * c - y_rel * s
            y_rot = x_rel * s + y_rel * c
            vertices[i] = pfx + x_rot
            vertices[i + 1] = pfy + y_rot
            x_rel, y_rel = x2 - pfx, y2 - pfy
            x_rot = x_rel * c - y_rel * s
            y_rot = x_rel * s + y_rel * c
            vertices[i + 3] = pfx + x_rot
            vertices[i + 4] = pfy + y_rot

    elif op == 8:
        pfy, pfz = y, z
        rad = math.radians(x)
        c, s = math.cos(rad), math.sin(rad)
        for i in range(0, len(vertices), 6):
            y1, z1 = vertices[i + 1], vertices[i + 2]
            y2, z2 = vertices[i + 4], vertices[i + 5]
            y_rel, z_rel = y1 - pfy, z1 - pfz
            y_rot = y_rel * c - z_rel * s
            z_rot = y_rel * s + z_rel * c
            vertices[i + 1] = pfy + y_rot
            vertices[i + 2] = pfz + z_rot
            y_rel, z_rel = y2 - pfy, z2 - pfz
            y_rot = y_rel * c - z_rel * s
            z_rot = y_rel * s + z_rel * c
            vertices[i + 4] = pfy + y_rot
            vertices[i + 5] = pfz + z_rot

    elif op == 9:
        pfx, pfz = y, z
        rad = math.radians(x)
        c, s = math.cos(rad), math.sin(rad)
        for i in range(0, len(vertices), 6):
            x1, z1 = vertices[i], vertices[i + 2]
            x2, z2 = vertices[i + 3], vertices[i + 5]
            x_rel, z_rel = x1 - pfx, z1 - pfz
            x_rot = x_rel * c + z_rel * s
            z_rot = z_rel * c - x_rel * s
            vertices[i] = pfx + x_rot
            vertices[i + 2] = pfz + z_rot
            x_rel, z_rel = x2 - pfx, z2 - pfz
            x_rot = x_rel * c + z_rel * s
            z_rot = z_rel * c - x_rel * s
            vertices[i + 3] = pfx + x_rot
            vertices[i + 5] = pfz + z_rot

    elif op == 10:
        for i in range(0, len(vertices), 6):
            vertices[i + 0] *= -1
            vertices[i + 3] *= -1
    elif op == 11:
        for i in range(0, len(vertices), 6):
            vertices[i + 1] *= -1
            vertices[i + 4] *= -1
    elif op == 12:
        for i in range(0, len(vertices), 6):
            vertices[i + 2] *= -1
            vertices[i + 5] *= -1
    elif op == 13:
        for i in range(0, len(vertices), 6):
            for j in range(6):
                vertices[i + j] *= -1

    elif op == 14:
        sh_y, sh_z = y, z
        for i in range(0, len(vertices), 6):
            x1, y1, z1 = vertices[i], vertices[i + 1], vertices[i + 2]
            vertices[i] = x1 + sh_y * y1 + sh_z * z1
            x2, y2, z2 = vertices[i + 3], vertices[i + 4], vertices[i + 5]
            vertices[i + 3] = x2 + sh_y * y2 + sh_z * z2

    elif op == 15:
        sh_x, sh_z = x, z
        for i in range(0, len(vertices), 6):
            x1, y1, z1 = vertices[i], vertices[i + 1], vertices[i + 2]
            vertices[i + 1] = y1 + sh_x * x1 + sh_z * z1
            x2, y2, z2 = vertices[i + 3], vertices[i + 4], vertices[i + 5]
            vertices[i + 4] = y2 + sh_x * x2 + sh_z * z2

    elif op == 16:
        sh_x, sh_y = x, y
        for i in range(0, len(vertices), 6):
            x1, y1, z1 = vertices[i], vertices[i + 1], vertices[i + 2]
            vertices[i + 2] = z1 + sh_x * x1 + sh_y * y1
            x2, y2, z2 = vertices[i + 3], vertices[i + 4], vertices[i + 5]
            vertices[i + 5] = z2 + sh_x * x2 + sh_y * y2


def obtener_ayuda_parametros(op: int) -> List[str]:
    if op == 0:
        return ["Ninguno"]
    if op == 1:
        return ["Desplazamiento X", "Desplazamiento Y", "Desplazamiento Z"]
    if op == 2:
        return ["Factor de Escala (X)", "Ignorar (Y)", "Ignorar (Z)"]
    if op == 3:
        return ["Factor de Escala (X)", "Punto Fijo X (Y)", "Punto Fijo Y (Z)"]
    if op in [4, 5, 6]:
        return ["Ángulo (X)", "Ignorar (Y)", "Ignorar (Z)"]
    if op == 7:
        return ["Ángulo (X)", "Punto Fijo X (Y)", "Punto Fijo Y (Z)"]
    if op == 8:
        return ["Ángulo (X)", "Punto Fijo Y (Y)", "Punto Fijo Z (Z)"]
    if op == 9:
        return ["Ángulo (X)", "Punto Fijo X (Y)", "Punto Fijo Z (Z)"]
    if op in [10, 11, 12, 13]:
        return ["Ninguno", "Ignorar (Y)", "Ignorar (Z)"]
    if op == 14:
        return ["Ignorar (X)", "Factor Sesgado Y (Y)", "Factor Sesgado Z (Z)"]
    if op == 15:
        return ["Factor Sesgado X (X)", "Ignorar (Y)", "Factor Sesgado Z (Z)"]
    if op == 16:
        return ["Factor Sesgado X (X)", "Factor Sesgado Y (Y)", "Ignorar (Z)"]
    return ["Parámetros no definidos (X, Y, Z)"]


def dibujar_ventana_principal():
    glClearColor(1.0, 1.0, 1.0, 1)
    glClear(GL_COLOR_BUFFER_BIT)

    dibujar_texto(300, 680, "TRANSFORMACIONES 3D", (0.0, 0.0, 0.0))

    dibujar_cuadro(20, 450, 250, 200, (0.9, 0.9, 0.9))
    dibujar_texto(30, 630, "SELECCIONAR PLANO:", (0.0, 0.0, 0.0))
    for i in range(3):
        dibujar_boton(40, 570 - i * 50, 210, 40, PLANO_NOMBRES[i], vista_plano == i)

    dibujar_cuadro(290, 450, 300, 200, (0.9, 0.9, 0.9))
    dibujar_texto(310, 630, "FIGURA Y TRANSFORMACION:", (0.0, 0.0, 0.0))
    dibujar_boton(310, 570, 260, 40, f"Figura: {figura_actual.upper()}")
    txt_tr = TRANSFORMACIONES[operacion_actual] if operacion_actual < len(TRANSFORMACIONES) else "Seleccionar"
    dibujar_boton(310, 520, 260, 40, f"Transformacion: {txt_tr}")

    dibujar_cuadro(610, 450, 270, 200, (0.9, 0.9, 0.9))
    dibujar_texto(630, 630, "PARAMETROS ACTUALES", (0.0, 0.0, 0.0))
    dibujar_texto(630, 580, f"X: {parametros[0]:.2f}", (0.0, 0.0, 0.0))
    dibujar_texto(630, 550, f"Y: {parametros[1]:.2f}", (0.0, 0.0, 0.0))
    dibujar_texto(630, 520, f"Z: {parametros[2]:.2f}", (0.0, 0.0, 0.0))

    dibujar_cuadro(20, 20, 860, 410, (0.1, 0.1, 0.1))

    aplicar_transformacion(operacion_actual, *parametros)

    if vista_plano == 0:
        dibujar_ejes_yz()
    elif vista_plano == 1:
        dibujar_ejes_isometrico()
    else:
        dibujar_ejes_lateral()
    dibujar_figura()

    info = f"Plano: {PLANO_NOMBRES[vista_plano]} | Figura: {figura_actual.upper()} | Transformación: {txt_tr}"
    dibujar_texto(30, 30, info, (0.0, 0.0, 0.0))
    dibujar_texto(30, 10, "Click en los paneles | ESC: salir", (0.0, 0.0, 0.0))

    if show_figura_window:
        dibujar_ventana_figuras()
    if show_transform_window:
        dibujar_ventana_transformaciones()
    if show_params_window:
        dibujar_ventana_parametros()


def dibujar_ventana_figuras():
    dibujar_cuadro(200, 200, 500, 300, (0.7, 0.7, 0.7))
    dibujar_texto(350, 470, "SELECCIONAR FIGURA", (0.0, 0.0, 0.0))
    figs = list(FIGURAS.keys())
    for i, f in enumerate(figs):
        dibujar_boton(250, 400 - i * 60, 400, 50, f.upper(), figura_actual == f)
    dibujar_boton(350, 220, 200, 40, "CERRAR")


def dibujar_ventana_transformaciones():
    dibujar_cuadro(150, 80, 600, 520, (0.7, 0.7, 0.7))
    dibujar_texto(260, 570, "SELECCIONAR TRANSFORMACIÓN", (0.0, 0.0, 0.0))
    start_y = 540
    height = 25
    for i, nombre in enumerate(TRANSFORMACIONES):
        dibujar_boton(170, start_y - i * height, 560, height - 2, f"{i}: {nombre}", operacion_actual == i)
    dibujar_boton(350, 90, 200, 35, "CERRAR")


def dibujar_caja_input(x, y, w, h, texto, activo):
    color = (0.3, 0.5, 0.8) if activo else (0.8, 0.8, 0.8)
    dibujar_cuadro(x, y, w, h, color)
    dibujar_texto(x + 5, y + (h - 15) / 2, texto, (0.0, 0.0, 0.0))


def dibujar_ventana_parametros():
    global editing_param_index
    dibujar_cuadro(250, 150, 500, 350, (0.7, 0.7, 0.7))
    dibujar_texto(330, 470, "INGRESAR PARÁMETROS", (0.0, 0.0, 0.0))
    tr = TRANSFORMACIONES[operacion_actual]
    dibujar_texto(270, 440, f"Transformación: {tr}", (0.0, 0.0, 0.0))

    dibujar_cuadro(590, 260, 150, 180, (0.6, 0.6, 0.6))
    dibujar_texto(600, 420, "REQUERIDOS:", (0.0, 0.0, 0.0))
    ayuda = obtener_ayuda_parametros(operacion_actual)
    for i, linea in enumerate(ayuda):
        if i >= 3:
            break
        if "Ninguno" in linea and i == 0:
            dibujar_texto(600, 380, "No requiere entrada.", (0.0, 0.0, 0.0))
            break
        elif "Ninguno" in linea and i > 0:
            break
        dibujar_texto(600, 400 - i * 20, f"P{i + 1}: {linea}", (0.0, 0.0, 0.0))

    y_start = 370
    labels = ["X:", "Y:", "Z:"]
    ayuda_lines = obtener_ayuda_parametros(operacion_actual)
    for i in range(3):
        dibujar_texto(270, y_start + 10 - i * 40, labels[i], (0.0, 0.0, 0.0))
        y_box = y_start - i * 40
        is_required = True
        if "Ninguno" in ayuda_lines[0] or (i < len(ayuda_lines) and "Ignorar" in ayuda_lines[i]):
            is_required = False
        activo = (editing_param_index == i) if is_required else False
        dibujar_caja_input(460, y_box, 120, 30, param_inputs[i], activo)

    dibujar_boton(270, 190, 150, 40, "APLICAR")
    dibujar_boton(430, 190, 150, 40, "CANCELAR")
    dibujar_texto(260, 160, "Escribe los números en las pestañas.", (0.0, 0.0, 0.0))


def manejar_click(x, y):
    global show_figura_window, show_transform_window, show_params_window
    global vista_plano, figura_actual, operacion_actual, editing_param_index, param_inputs, parametros

    y = WINDOW_HEIGHT - y

    if show_figura_window or show_transform_window or show_params_window:
        if show_figura_window:
            if 350 <= x <= 550 and 220 <= y <= 260:
                show_figura_window = False
            figs = list(FIGURAS.keys())
            for i, f in enumerate(figs):
                if 250 <= x <= 650 and 400 - i * 60 <= y <= 450 - i * 60:
                    figura_actual = f
                    cargar_figura(f)
                    operacion_actual = 0
                    show_figura_window = False
                    break
        elif show_transform_window:
            if 350 <= x <= 550 and 90 <= y <= 125:
                show_transform_window = False
            start_y = 540
            height = 25
            for i in range(len(TRANSFORMACIONES)):
                if 170 <= x <= 730 and start_y - i * height <= y <= start_y - i * height + height - 2:
                    operacion_actual = i
                    parametros = [0.0] * 3
                    param_inputs = ["0.0"] * 3
                    editing_param_index = 0
                    show_transform_window = False

                    if operacion_actual == 0 or (operacion_actual >= 10 and operacion_actual <= 13):
                        aplicar_transformacion(operacion_actual, *parametros)
                        editing_param_index = -1
                    else:
                        show_params_window = True

                    break
        elif show_params_window:
            if 430 <= x <= 580 and 190 <= y <= 230:
                show_params_window = False
                editing_param_index = -1
            elif 270 <= x <= 420 and 190 <= y <= 230:
                for i in range(3):
                    try:
                        parametros[i] = float(param_inputs[i] if param_inputs[i] else "0.0")
                        param_inputs[i] = str(parametros[i])
                    except ValueError:
                        parametros[i] = 0.0
                        param_inputs[i] = "0.0"

                aplicar_transformacion(operacion_actual, *parametros)
                show_params_window = False
                editing_param_index = -1
            else:
                box_coords = [(460, 370), (460, 330), (460, 290)]
                box_w, box_h = 120, 30
                ayuda = obtener_ayuda_parametros(operacion_actual)
                editable_indices = [i for i, line in enumerate(ayuda) if "Ignorar" not in line and "Ninguno" not in ayuda[0] and i < 3]
                new_editing_index = -1
                for i in range(3):
                    if box_coords[i][0] <= x <= box_coords[i][0] + box_w and box_coords[i][1] <= y <= box_coords[i][1] + box_h:
                        new_editing_index = i if i in editable_indices else -1
                        break

                if new_editing_index != editing_param_index:
                    editing_param_index = new_editing_index
                    if editing_param_index != -1 and param_inputs[editing_param_index] == "0.0":
                        param_inputs[editing_param_index] = ""

        glutPostRedisplay()
        return

    if 20 <= x <= 270 and 450 <= y <= 650:
        for i in range(3):
            if 40 <= x <= 250 and 570 - i * 50 <= y <= 610 - i * 50:
                vista_plano = i
                glutPostRedisplay()
                return
    elif 290 <= x <= 590 and 450 <= y <= 650:
        if 310 <= x <= 570 and 570 <= y <= 610:
            show_figura_window = True
        elif 310 <= x <= 570 and 520 <= y <= 560:
            show_transform_window = True
        glutPostRedisplay()


def keyboard(key, x, y):
    global show_params_window, editing_param_index, param_inputs, parametros

    k = key.decode("utf-8") if isinstance(key, bytes) else key

    if k == "\x1b":
        if show_params_window:
            show_params_window = False
            editing_param_index = -1
            glutPostRedisplay()
        else:
            sys.exit(0)
        return

    if show_params_window and editing_param_index != -1:
        idx = editing_param_index
        current_input = param_inputs[idx]

        if k == "-":
            if current_input.startswith("-"):
                param_inputs[idx] = current_input.replace("-", "", 1)
            else:
                param_inputs[idx] = "-" + current_input

        elif k in "0123456789.":
            if k == "." and "." in current_input:
                return
            param_inputs[idx] += k

        elif k in ("\b", "\x7f"):
            if len(current_input) > 0:
                param_inputs[idx] = current_input[:-1]

        elif k in ("\r", "\n"):
            if current_input.endswith('.'):
                current_input = current_input[:-1]
            try:
                val = float(current_input if current_input else "0.0")
            except ValueError:
                val = 0.0
            parametros[idx] = val
            param_inputs[idx] = str(val)

            ayuda = obtener_ayuda_parametros(operacion_actual)
            editable_indices = [i for i, line in enumerate(ayuda) if "Ignorar" not in line and "Ninguno" not in ayuda[0] and i < 3]
            try:
                current_pos = editable_indices.index(idx)
                if current_pos + 1 < len(editable_indices):
                    editing_param_index = editable_indices[current_pos + 1]
                    if param_inputs[editing_param_index] == "0.0":
                        param_inputs[editing_param_index] = ""
                else:
                    editing_param_index = -1
            except ValueError:
                editing_param_index = -1

        glutPostRedisplay()
        return

    if k == "\x70":
        print(f"Plano: {vista_plano}, Figura: {figura_actual}, Operacion: {operacion_actual}, Param: {parametros}")


def special_input(key, x, y):
    global show_figura_window
    if key == GLUT_KEY_F1:
        show_figura_window = not show_figura_window
    glutPostRedisplay()


def mouse(button, state, x, y):
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        manejar_click(x, y)


def reshape(width, height):
    global WINDOW_WIDTH, WINDOW_HEIGHT
    if width <= 0 or height <= 0:
        return
    WINDOW_WIDTH, WINDOW_HEIGHT = width, height
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def cargar_figura(nombre: str):
    global vertices, vertices_originales

    vertices_data: List[float] = []

    if nombre == "cubo":
        vertices_data = [
            -40,
            -40,
            -40,
            40,
            -40,
            -40,
            40,
            -40,
            -40,
            40,
            40,
            -40,
            40,
            40,
            -40,
            -40,
            40,
            -40,
            -40,
            40,
            -40,
            -40,
            -40,
            -40,
            40,
            -40,
            -40,
            40,
            40,
            -40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            -40,
            40,
            40,
            -40,
            40,
            40,
            -40,
            -40,
            40,
            40,
            40,
            -40,
            -40,
            -40,
            -40,
            40,
            -40,
            -40,
            -40,
            -40,
            40,
            -40,
            -40,
            40,
            -40,
            40,
            -40,
            -40,
            40,
            40,
            -40,
            -40,
            40,
            40,
            40,
            40,
            40,
            40,
            40,
            -40,
            40,
            40,
            -40,
            40,
            40,
            -40,
            -40,
            40,
            40,
            40,
            40,
            -40,
        ]
    elif nombre == "cilindro":
        R_cyl = 40.0
        H_cyl = 40.0
        N_cyl = 12
        points_top = []
        points_bottom = []
        for i in range(N_cyl):
            angle = 2 * math.pi * i / N_cyl
            x_coord = R_cyl * math.cos(angle)
            y_coord = R_cyl * math.sin(angle)
            points_top.append((x_coord, y_coord, H_cyl))
            points_bottom.append((x_coord, y_coord, -H_cyl))
        for i in range(N_cyl):
            x1, y1, z1 = points_top[i]
            x2, y2, z2 = points_top[(i + 1) % N_cyl]
            vertices_data.extend([x1, y1, z1, x2, y2, z2])
            x1, y1, z1 = points_bottom[i]
            x2, y2, z2 = points_bottom[(i + 1) % N_cyl]
            vertices_data.extend([x1, y1, z1, x2, y2, z2])
        for i in range(N_cyl):
            x1, y1, z1 = points_top[i]
            x2, y2, z2 = points_bottom[i]
            vertices_data.extend([x1, y1, z1, x2, y2, z2])

    elif nombre == "cono":
        R = 40.0
        H = 40.0
        N = 12
        V_PUNTA = (0.0, 0.0, H)
        points_base = []
        for i in range(N):
            angle = 2 * math.pi * i / N
            x_coord = R * math.cos(angle)
            y_coord = R * math.sin(angle)
            points_base.append((x_coord, y_coord, -H))

        for i in range(N):
            p1 = points_base[i]
            p2 = points_base[(i + 1) % N]
            vertices_data.extend([p1[0], p1[1], p1[2], p2[0], p2[1], p2[2]])

        for p_base in points_base:
            vertices_data.extend([p_base[0], p_base[1], p_base[2], V_PUNTA[0], V_PUNTA[1], V_PUNTA[2]])

    vertices = vertices_data[:]
    vertices_originales = vertices_data[:]
    print(f"Figura '{nombre}' cargada.")


def idle():
    glutPostRedisplay()


def display():
    dibujar_ventana_principal()
    glutSwapBuffers()


def main():
    global MAIN_WINDOW_ID

    cargar_figura(figura_actual)

    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(50, 50)
    MAIN_WINDOW_ID = glutCreateWindow(b"Transformaciones 3D")

    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutMouseFunc(mouse)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special_input)
    glutIdleFunc(idle)

    reshape(WINDOW_WIDTH, WINDOW_HEIGHT)

    print("Iniciando la aplicación. ESC para salir.")
    glutMainLoop()


if __name__ == "__main__":
    main()
