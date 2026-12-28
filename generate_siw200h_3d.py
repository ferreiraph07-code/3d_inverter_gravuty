#!/usr/bin/env python3
"""
Procedural 3D CAD / Mesh Generator for the WEG SIW200H M050 W00 Hybrid Inverter
and its complete Hybrid System installation (per WEG Datasheet, Manual & Hybrid Guide R1).

Upgrades from Hybrid Installation Guide R1:
- Blue-indigo PV/Battery MC4 connectors (#243b8c) matching real hardware photos
- Hinged matte-black METER/CT/RS485 protective cover + 8-pin port
- Sculpted beveled Wi-Fi/4G monitoring stick with front label area
- Hexagonal EPS & GRID AC connector flanges + bolted 4-screw PARALLEL/DRM plate
- Complete WEG High-Voltage Battery (SBW CB050/CB100) with right-side Power/PCS/DC+/DC-/SOC LEDs
  and left-side Breather Valve, DC Switch, LINK IN/OUT + H2 terminators, and Ground terminals
- Color-coded 3D cables (DC+ red, DC- black, BMS black, PE green-yellow, RS485 dashed)
- Hybrid AC Panel (EPS 220V + GRID 220V breakers), CHNT DDSU666 DIN-rail Smart Meter + CT clamp,
  and mandatory 220V/127V EPS Transformer (TRAFO)

Exports in /home/antigravity/siw200h_m050_3d/:
1) WEG_SIW200H_M050.{glb,stl,obj,mtl}                  (Inverter only, exact 434 x 418 x 185 mm)
2) WEG_SIW200H_M050_Sistema_Hibrido.{glb,stl,obj,mtl}  (Full hybrid system with battery, cables, QDC, meter, TRAFO)
"""

import json
import math
import os
import struct
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

Vec3 = Tuple[float, float, float]


@dataclass
class Material:
    name: str
    rgba: Tuple[float, float, float, float]
    metallic: float = 0.0
    roughness: float = 0.5


@dataclass
class MeshPart:
    name: str
    material: str
    vertices: List[Vec3] = field(default_factory=list)
    normals: List[Vec3] = field(default_factory=list)
    indices: List[int] = field(default_factory=list)

    def add_triangle(self, p0: Vec3, p1: Vec3, p2: Vec3, n: Vec3 = None):
        if n is None:
            ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            if ln < 1e-12:
                return
            n = (nx / ln, ny / ln, nz / ln)
        base = len(self.vertices)
        self.vertices.extend([p0, p1, p2])
        self.normals.extend([n, n, n])
        self.indices.extend([base, base + 1, base + 2])

    def add_quad(self, p0: Vec3, p1: Vec3, p2: Vec3, p3: Vec3, n: Vec3 = None):
        self.add_triangle(p0, p1, p2, n)
        self.add_triangle(p0, p2, p3, n)


def add_box(mesh: MeshPart, cx: float, cy: float, cz: float, sx: float, sy: float, sz: float):
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    x0, x1 = cx - hx, cx + hx
    y0, y1 = cy - hy, cy + hy
    z0, z1 = cz - hz, cz + hz
    mesh.add_quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1))
    mesh.add_quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (0, 0, -1))
    mesh.add_quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (1, 0, 0))
    mesh.add_quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (-1, 0, 0))
    mesh.add_quad((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), (0, 1, 0))
    mesh.add_quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (0, -1, 0))


def rounded_rect_profile(w: float, h: float, r: float, segs_per_corner: int = 8) -> List[Tuple[float, float]]:
    r = min(r, w * 0.49, h * 0.49)
    hw, hh = w / 2.0 - r, h / 2.0 - r
    corners = [
        (hw, hh, 0.0, math.pi / 2.0),
        (-hw, hh, math.pi / 2.0, math.pi),
        (-hw, -hh, math.pi, 3.0 * math.pi / 2.0),
        (hw, -hh, 3.0 * math.pi / 2.0, 2.0 * math.pi),
    ]
    pts: List[Tuple[float, float]] = []
    for cx, cy, a0, a1 in corners:
        for i in range(segs_per_corner + 1):
            a = a0 + (a1 - a0) * (i / segs_per_corner)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def add_rounded_extrusion_z(
    mesh: MeshPart,
    cx: float,
    cy: float,
    z0: float,
    z1: float,
    w: float,
    h: float,
    r: float,
    bevel_front: float = 0.0,
    bevel_back: float = 0.0,
    segs: int = 8,
):
    rings: List[Tuple[float, List[Tuple[float, float]]]] = []
    if bevel_back > 0.0:
        rings.append((z0, rounded_rect_profile(w - 2 * bevel_back, h - 2 * bevel_back, max(1.0, r - bevel_back), segs)))
        rings.append((z0 + bevel_back, rounded_rect_profile(w, h, r, segs)))
    else:
        rings.append((z0, rounded_rect_profile(w, h, r, segs)))

    if bevel_front > 0.0:
        rings.append((z1 - bevel_front, rounded_rect_profile(w, h, r, segs)))
        rings.append((z1, rounded_rect_profile(w - 2 * bevel_front, h - 2 * bevel_front, max(1.0, r - bevel_front), segs)))
    else:
        rings.append((z1, rounded_rect_profile(w, h, r, segs)))

    for ri in range(len(rings) - 1):
        za, pa = rings[ri]
        zb, pb = rings[ri + 1]
        n = len(pa)
        for i in range(n):
            j = (i + 1) % n
            p0 = (cx + pa[i][0], cy + pa[i][1], za)
            p1 = (cx + pa[j][0], cy + pa[j][1], za)
            p2 = (cx + pb[j][0], cy + pb[j][1], zb)
            p3 = (cx + pb[i][0], cy + pb[i][1], zb)
            mesh.add_quad(p0, p1, p2, p3)

    zf, pf = rings[-1]
    zb, pb = rings[0]
    n = len(pf)
    for i in range(n):
        j = (i + 1) % n
        mesh.add_triangle((cx, cy, zf), (cx + pf[i][0], cy + pf[i][1], zf), (cx + pf[j][0], cy + pf[j][1], zf), (0, 0, 1))
        mesh.add_triangle((cx, cy, zb), (cx + pb[j][0], cy + pb[j][1], zb), (cx + pb[i][0], cy + pb[i][1], zb), (0, 0, -1))


def add_cylinder_y(mesh: MeshPart, cx: float, y0: float, y1: float, cz: float, r0: float, r1: float = None, segs: int = 20):
    if r1 is None:
        r1 = r0
    if y1 < y0:
        y0, y1 = y1, y0
        r0, r1 = r1, r0
    for i in range(segs):
        a0 = 2.0 * math.pi * i / segs
        a1 = 2.0 * math.pi * ((i + 1) % segs) / segs
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        p00 = (cx + r0 * c0, y0, cz + r0 * s0)
        p01 = (cx + r0 * c1, y0, cz + r0 * s1)
        p11 = (cx + r1 * c1, y1, cz + r1 * s1)
        p10 = (cx + r1 * c0, y1, cz + r1 * s0)
        mesh.add_quad(p01, p00, p10, p11)
        mesh.add_triangle((cx, y0, cz), p00, p01, (0, -1, 0))
        mesh.add_triangle((cx, y1, cz), p11, p10, (0, 1, 0))


def add_cylinder_z(mesh: MeshPart, cx: float, cy: float, z0: float, z1: float, r: float, segs: int = 18):
    if z1 < z0:
        z0, z1 = z1, z0
    for i in range(segs):
        a0 = 2.0 * math.pi * i / segs
        a1 = 2.0 * math.pi * ((i + 1) % segs) / segs
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        p00 = (cx + r * c0, cy + r * s0, z0)
        p01 = (cx + r * c1, cy + r * s1, z0)
        p11 = (cx + r * c1, cy + r * s1, z1)
        p10 = (cx + r * c0, cy + r * s0, z1)
        mesh.add_quad(p00, p01, p11, p10)
        mesh.add_triangle((cx, cy, z0), p01, p00, (0, 0, -1))
        mesh.add_triangle((cx, cy, z1), p10, p11, (0, 0, 1))


def add_cylinder_x(mesh: MeshPart, x0: float, x1: float, cy: float, cz: float, r: float, segs: int = 16):
    if x1 < x0:
        x0, x1 = x1, x0
    for i in range(segs):
        a0 = 2.0 * math.pi * i / segs
        a1 = 2.0 * math.pi * ((i + 1) % segs) / segs
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        p00 = (x0, cy + r * c0, cz + r * s0)
        p01 = (x0, cy + r * c1, cz + r * s1)
        p11 = (x1, cy + r * c1, cz + r * s1)
        p10 = (x1, cy + r * c0, cz + r * s0)
        mesh.add_quad(p00, p01, p11, p10)
        mesh.add_triangle((x0, cy, cz), p01, p00, (-1, 0, 0))
        mesh.add_triangle((x1, cy, cz), p10, p11, (1, 0, 0))


def add_tube_polyline(mesh: MeshPart, pts: List[Vec3], radius: float, segs: int = 10):
    """Sweep a circular tube along a 3D polyline."""
    if len(pts) < 2:
        return
    # Compute smooth tangents and orthonormal frames
    frames = []
    for i in range(len(pts)):
        if i == 0:
            tx, ty, tz = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], pts[1][2] - pts[0][2]
        elif i == len(pts) - 1:
            tx, ty, tz = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]
        else:
            tx, ty, tz = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1], pts[i + 1][2] - pts[i - 1][2]
        tl = math.sqrt(tx * tx + ty * ty + tz * tz) or 1.0
        T = (tx / tl, ty / tl, tz / tl)
        up = (0.0, 0.0, 1.0) if abs(T[2]) < 0.85 else (1.0, 0.0, 0.0)
        bx = T[1] * up[2] - T[2] * up[1]
        by = T[2] * up[0] - T[0] * up[2]
        bz = T[0] * up[1] - T[1] * up[0]
        bl = math.sqrt(bx * bx + by * by + bz * bz) or 1.0
        B = (bx / bl, by / bl, bz / bl)
        N = (B[1] * T[2] - B[2] * T[1], B[2] * T[0] - B[0] * T[2], B[0] * T[1] - B[1] * T[0])
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ca, sa = math.cos(a), math.sin(a)
            ring.append((
                pts[i][0] + radius * (ca * N[0] + sa * B[0]),
                pts[i][1] + radius * (ca * N[1] + sa * B[1]),
                pts[i][2] + radius * (ca * N[2] + sa * B[2]),
            ))
        frames.append(ring)

    for i in range(len(frames) - 1):
        r0, r1 = frames[i], frames[i + 1]
        for s in range(segs):
            ns = (s + 1) % segs
            mesh.add_quad(r0[s], r0[ns], r1[ns], r1[s])


def get_materials() -> Dict[str, Material]:
    return {
        "chassis_white": Material("chassis_white", (0.945, 0.955, 0.968, 1.0), metallic=0.06, roughness=0.38),
        "chassis_charcoal": Material("chassis_charcoal", (0.208, 0.227, 0.251, 1.0), metallic=0.28, roughness=0.44),
        "faceplate_white": Material("faceplate_white", (0.97, 0.976, 0.985, 1.0), metallic=0.04, roughness=0.30),
        "heatsink_aluminum": Material("heatsink_aluminum", (0.275, 0.305, 0.335, 1.0), metallic=0.72, roughness=0.42),
        "inductor_cast": Material("inductor_cast", (0.34, 0.37, 0.40, 1.0), metallic=0.62, roughness=0.46),
        "plate_slate": Material("plate_slate", (0.263, 0.294, 0.325, 1.0), metallic=0.30, roughness=0.42),
        "battery_gray_shell": Material("battery_gray_shell", (0.42, 0.44, 0.48, 1.0), metallic=0.35, roughness=0.44),
        "hmi_bezel": Material("hmi_bezel", (0.075, 0.080, 0.090, 1.0), metallic=0.05, roughness=0.24),
        "lcd_yellowgreen": Material("lcd_yellowgreen", (0.46, 0.58, 0.10, 1.0), metallic=0.08, roughness=0.22),
        "weg_blue": Material("weg_blue", (0.00, 0.34, 0.62, 1.0), metallic=0.05, roughness=0.35),
        "mc4_indigo": Material("mc4_indigo", (0.220, 0.247, 0.541, 1.0), metallic=0.08, roughness=0.40),
        "grid_violet": Material("grid_violet", (0.314, 0.290, 0.588, 1.0), metallic=0.06, roughness=0.38),
        "ant_orange": Material("ant_orange", (0.68, 0.26, 0.16, 1.0), metallic=0.04, roughness=0.48),
        "ant_bronze": Material("ant_bronze", (0.30, 0.24, 0.20, 1.0), metallic=0.45, roughness=0.44),
        "dark_plastic": Material("dark_plastic", (0.115, 0.125, 0.140, 1.0), metallic=0.05, roughness=0.46),
        "handle_rubber": Material("handle_rubber", (0.14, 0.15, 0.17, 1.0), metallic=0.0, roughness=0.76),
        "steel_galvanized": Material("steel_galvanized", (0.78, 0.82, 0.86, 1.0), metallic=0.88, roughness=0.24),
        "screw_dark": Material("screw_dark", (0.16, 0.17, 0.19, 1.0), metallic=0.75, roughness=0.35),
        "led_green": Material("led_green", (0.14, 0.88, 0.38, 1.0), metallic=0.0, roughness=0.18),
        "led_blue": Material("led_blue", (0.18, 0.64, 0.98, 1.0), metallic=0.0, roughness=0.18),
        "led_red_off": Material("led_red_off", (0.42, 0.15, 0.15, 1.0), metallic=0.0, roughness=0.30),
        "cable_red": Material("cable_red", (0.82, 0.14, 0.14, 1.0), metallic=0.04, roughness=0.45),
        "cable_blue": Material("cable_blue", (0.10, 0.48, 0.88, 1.0), metallic=0.04, roughness=0.45),
        "cable_ground": Material("cable_ground", (0.64, 0.82, 0.12, 1.0), metallic=0.02, roughness=0.48),
        "cable_orange": Material("cable_orange", (0.90, 0.42, 0.08, 1.0), metallic=0.04, roughness=0.45),
        "brass": Material("brass", (0.80, 0.64, 0.24, 1.0), metallic=0.90, roughness=0.26),
        "qdc_box": Material("qdc_box", (0.86, 0.88, 0.91, 1.0), metallic=0.05, roughness=0.40),
        "trafo_core": Material("trafo_core", (0.28, 0.31, 0.35, 1.0), metallic=0.65, roughness=0.48),
        "meter_body": Material("meter_body", (0.82, 0.84, 0.87, 1.0), metallic=0.05, roughness=0.38),
    }


def build_inverter_parts() -> List[MeshPart]:
    """Build exact 434 x 418 x 185 mm WEG SIW200H M050 W00 inverter (centered at 0,0,0)."""
    parts: List[MeshPart] = []

    # 1. Main Charcoal/Slate Enclosure Body (434 x 418 mm, Z = -26 .. +72)
    p_body = MeshPart("01_Chassis_Charcoal_Body", "chassis_charcoal")
    add_rounded_extrusion_z(p_body, 0, 0, -26.0, 72.0, 434.0, 418.0, 16.0, bevel_front=2.0, bevel_back=2.0, segs=10)
    parts.append(p_body)

    # 2. Front White Cover (432 x 416 mm, Z = +72 .. +92.5)
    p_front = MeshPart("02_Front_Faceplate", "faceplate_white")
    add_rounded_extrusion_z(p_front, 0, 0, 72.0, 92.5, 432.0, 416.0, 15.0, bevel_front=3.0, bevel_back=0.0, segs=10)
    parts.append(p_front)

    # 3. Four Corner Stainless Hex Socket Screws
    p_screws = MeshPart("03_Front_Corner_Screws", "steel_galvanized")
    for sx in (-193.0, 193.0):
        for sy in (-185.0, 185.0):
            add_cylinder_z(p_screws, sx, sy, 91.5, 93.6, 4.8, segs=16)
    parts.append(p_screws)

    # 4. WEG Logo Badge
    p_logo = MeshPart("04_WEG_Logo_Badge", "weg_blue")
    add_box(p_logo, 0.0, 106.0, 93.1, 74.0, 34.0, 1.2)
    parts.append(p_logo)

    # 5. HMI Control Panel Bezel + Yellow-Green Dot-Matrix LCD + LEDs + Touch Buttons
    p_hmi = MeshPart("05_HMI_Control_Panel_Bezel", "hmi_bezel")
    add_rounded_extrusion_z(p_hmi, 0.0, -64.0, 92.0, 95.5, 108.0, 128.0, 13.0, bevel_front=1.8, segs=8)
    parts.append(p_hmi)

    p_lcd = MeshPart("06_HMI_LCD_Display", "lcd_yellowgreen")
    add_box(p_lcd, 0.0, -39.0, 95.8, 66.0, 40.0, 0.9)
    parts.append(p_lcd)

    p_led_r = MeshPart("07_LED_Fault_Red", "led_red_off")
    add_cylinder_z(p_led_r, -24.0, -75.0, 95.3, 96.2, 2.8, segs=12)
    parts.append(p_led_r)

    p_led_b = MeshPart("08_LED_Battery_Blue", "led_blue")
    add_cylinder_z(p_led_b, 0.0, -75.0, 95.3, 96.2, 2.8, segs=12)
    parts.append(p_led_b)

    p_led_g = MeshPart("09_LED_Normal_Green", "led_green")
    add_cylinder_z(p_led_g, 24.0, -75.0, 95.3, 96.2, 2.8, segs=12)
    parts.append(p_led_g)

    p_btns = MeshPart("10_HMI_Touch_Buttons", "steel_galvanized")
    for bx in (-30.0, -10.0, 10.0, 30.0):
        add_cylinder_z(p_btns, bx, -100.0, 95.3, 96.1, 4.5, segs=14)
    parts.append(p_btns)

    # 6. Side Recessed Carrying Handles (Left & Right)
    p_handles = MeshPart("11_Side_Carrying_Handles", "handle_rubber")
    for side in (-1.0, 1.0):
        hx = side * 216.5
        add_box(p_handles, hx, 0.0, 22.0, 4.5, 114.0, 32.0)
        for ry in (-32.0, -16.0, 0.0, 16.0, 32.0):
            add_box(p_handles, side * 218.2, ry, 22.0, 2.0, 6.0, 22.0)
    parts.append(p_handles)

    # 7. Rear Die-Cast Heatsink (21 full-height fins left/center) + vertical 4-lobe inductor housing (right, x=+150) per IMG_9334
    p_heat = MeshPart("12_Rear_Heatsink_Aluminum", "heatsink_aluminum")
    add_rounded_extrusion_z(p_heat, 0.0, 0.0, -30.0, -25.5, 434.0, 418.0, 12.0, bevel_back=1.5, segs=8)
    for i in range(13):
        add_box(p_heat, -206.0 + i * 15.0, 0.0, -55.0, 3.2, 412.0, 58.0)
    for i in range(8):
        add_box(p_heat, -8.0 + i * 15.0, 0.0, -55.0, 3.2, 412.0, 58.0)
    add_box(p_heat, -215.2, 0.0, -7.0, 3.5, 418.0, 158.0)
    add_box(p_heat, 215.2, 0.0, -7.0, 3.5, 418.0, 158.0)
    parts.append(p_heat)

    p_ind = MeshPart("12b_Rear_Vertical_4Lobe_Inductor", "inductor_cast")
    add_rounded_extrusion_z(p_ind, 150.0, 0.0, -82.0, -26.0, 82.0, 388.0, 14.0, bevel_back=3.5, segs=8)
    for ly in (-142.0, -47.0, 47.0, 142.0):
        add_rounded_extrusion_z(p_ind, 150.0, ly, -78.0, -32.0, 94.0, 72.0, 12.0, bevel_back=3.0, segs=6)
    for rx in (126.0, 138.0, 150.0, 162.0, 174.0):
        add_box(p_ind, rx, 0.0, -83.0, 2.2, 372.0, 2.4)
    parts.append(p_ind)

    # 8. Wall Mounting Bracket (Suporte de Parede)
    p_bracket = MeshPart("13_Wall_Mounting_Bracket", "steel_galvanized")
    add_box(p_bracket, 0.0, 140.0, -98.0, 320.0, 96.0, 5.0)
    add_box(p_bracket, 0.0, 186.0, -91.0, 320.0, 6.0, 14.0)
    add_box(p_bracket, 0.0, 94.0, -93.0, 320.0, 6.0, 10.0)
    for hx in (-132.0, 132.0):
        add_box(p_bracket, hx, 165.0, -87.0, 24.0, 36.0, 18.0)
    for bx, by in [(-135, 166), (0, 166), (135, 166), (-85, 114), (85, 114)]:
        add_cylinder_z(p_bracket, bx, by, -104.0, -95.0, 6.5, segs=6)
    parts.append(p_bracket)

    # 9. Bottom Terminal Bulkhead Plate (426 x 80 mm, z: -8..+72 per IMG_9281)
    p_bottom_plate = MeshPart("14_Bottom_Terminal_Bulkhead", "chassis_charcoal")
    add_box(p_bottom_plate, 0.0, -207.2, 32.0, 426.0, 4.0, 80.0)
    add_box(p_bottom_plate, 0.0, -210.0, -9.5, 426.0, 3.5, 3.0)
    parts.append(p_bottom_plate)

    # 10. DC SWITCH (x=-174, z=+34, ZBENY rotary blade, no red ring)
    p_dc_sw = MeshPart("15_Terminal_A_DC_Switch", "dark_plastic")
    add_cylinder_y(p_dc_sw, -174.0, -215.5, -209.0, 34.0, 20.5, 21.5, segs=24)
    add_box(p_dc_sw, -174.0, -225.0, 34.0, 46.0, 19.0, 13.5)
    parts.append(p_dc_sw)
    p_dc_scr = MeshPart("15b_DC_Switch_Center_Screw", "steel_galvanized")
    add_cylinder_y(p_dc_scr, -174.0, -235.1, -234.2, 34.0, 2.7, 2.7, segs=12)
    parts.append(p_dc_scr)

    # 11. PV1 (-125), PV2 (-96) Black MC4 & BAT (-67) Indigo-Body + Black-Cap MC4 (+ z=49, - z=21)
    p_mc4_orings = MeshPart("16_MC4_White_ORings", "faceplate_white")
    p_mc4_pv = MeshPart("16b_PV1_PV2_Black_MC4", "dark_plastic")
    p_mc4_bat_ind = MeshPart("16c_BAT_Indigo_MC4_Body", "mc4_indigo")
    p_mc4_caps = MeshPart("16d_MC4_Lower_Sleeves_And_Caps", "dark_plastic")
    for cx in (-125.0, -96.0, -67.0):
        for cz in (49.0, 21.0):
            add_cylinder_y(p_mc4_orings, cx, -210.4, -209.0, cz, 9.8, 9.9, segs=16)
            add_box(p_mc4_caps, cx, -240.0, cz, 20.0, 6.0, 12.8)
    for cx in (-125.0, -96.0):
        for cz in (49.0, 21.0):
            add_cylinder_y(p_mc4_pv, cx, -221.0, -210.4, cz, 8.8, 9.0, segs=16)
            add_box(p_mc4_pv, cx, -229.0, cz, 15.5, 16.0, 12.5)
    for cz in (49.0, 21.0):
        add_cylinder_y(p_mc4_bat_ind, -67.0, -226.0, -210.4, cz, 8.8, 9.0, segs=16)
        add_box(p_mc4_bat_ind, -67.0, -222.0, cz, 15.5, 9.0, 12.5)
        add_box(p_mc4_caps, -67.0, -231.5, cz, 15.5, 11.0, 12.5)
    parts.extend([p_mc4_orings, p_mc4_pv, p_mc4_bat_ind, p_mc4_caps])

    # 12. METER/CT/RS485 (-26,34), BMS (10,51), ANTENNA (10,17)
    p_comm = MeshPart("17_METER_BMS_LAN_WiFi_Ports", "dark_plastic")
    add_box(p_comm, -26.0, -220.0, 34.0, 29.0, 22.0, 30.0)
    add_box(p_comm, -26.0, -232.8, 34.0, 27.0, 3.5, 27.0)
    add_cylinder_y(p_comm, 10.0, -215.0, -209.0, 51.0, 13.0, 13.2, segs=6)
    add_cylinder_y(p_comm, 10.0, -229.5, -215.0, 51.0, 12.4, 11.4, segs=18)
    add_cylinder_y(p_comm, 110.0, -215.0, -209.0, 50.0, 13.5, 13.7, segs=6)
    add_cylinder_y(p_comm, 110.0, -229.5, -215.0, 50.0, 12.6, 11.6, segs=18)
    add_cylinder_y(p_comm, 130.0, -215.0, -209.0, 24.0, 15.0, 15.2, segs=6)
    add_cylinder_y(p_comm, 130.0, -228.5, -215.0, 24.0, 13.8, 13.3, segs=18)
    parts.append(p_comm)

    p_ant_o = MeshPart("17b_ANTENNA_Orange_ORing", "ant_orange")
    add_cylinder_y(p_ant_o, 10.0, -210.2, -209.0, 17.0, 9.3, 9.4, segs=16)
    p_ant_n = MeshPart("17c_ANTENNA_Bronze_Nut", "ant_bronze")
    add_cylinder_y(p_ant_n, 10.0, -213.0, -210.2, 17.0, 8.9, 8.9, segs=16)
    p_ant_c = MeshPart("17d_ANTENNA_SMA_Cap", "dark_plastic")
    add_cylinder_y(p_ant_c, 10.0, -227.0, -213.0, 17.0, 4.2, 4.4, segs=14)
    parts.extend([p_ant_o, p_ant_n, p_ant_c])

    # 13. Optional WEG Wi-Fi Stick mounted at WiFi/4G/USB (130, 24)
    p_wifi = MeshPart("18_Terminal_F_WiFi_Dongle", "dark_plastic")
    add_rounded_extrusion_z(p_wifi, 130.0, -264.0, 13.0, 35.0, 38.0, 72.0, 7.0, bevel_front=2.0, bevel_back=2.0, segs=6)
    parts.append(p_wifi)
    p_wifi_lbl = MeshPart("18b_WiFi_QR_Sticker", "faceplate_white")
    add_box(p_wifi_lbl, 130.0, -264.0, 35.3, 24.0, 30.0, 0.5)
    parts.append(p_wifi_lbl)

    # 14. Bolted 4-Screw Plate (x=59, z=34, 62x58) + Valve / DRM / PARALLEL1 / PARALLEL2
    p_comm_plate = MeshPart("19_Terminals_GHLM_Plate", "plate_slate")
    add_box(p_comm_plate, 59.0, -210.25, 34.0, 62.0, 2.5, 58.0)
    parts.append(p_comm_plate)
    p_comm_scr = MeshPart("19c_GHLM_Stainless_Screws", "steel_galvanized")
    for sx in (33.0, 85.0):
        for sz in (10.0, 58.0):
            add_cylinder_y(p_comm_scr, sx, -213.2, -211.2, sz, 3.4, 3.6, segs=12)
    parts.append(p_comm_scr)
    p_ghlm = MeshPart("19b_Terminals_GHLM_Glands", "dark_plastic")
    add_cylinder_y(p_ghlm, 45.0, -218.0, -211.5, 46.0, 9.5, 9.8, segs=6)
    for gx, gz in ((73.0, 46.0), (45.0, 22.0), (73.0, 22.0)):
        add_cylinder_y(p_ghlm, gx, -218.0, -211.5, gz, 8.8, 9.0, segs=6)
        add_cylinder_y(p_ghlm, gx, -226.5, -218.0, gz, 7.2, 8.2, segs=14)
    parts.append(p_ghlm)

    # 15. EPS (162, 49) & GRID (192, 23) with black hex nut + purple/violet cap
    p_ac = MeshPart("20_Terminals_IJ_EPS_Grid_AC", "dark_plastic")
    add_cylinder_y(p_ac, 162.0, -216.0, -209.0, 49.0, 18.5, 18.8, segs=6)
    add_cylinder_y(p_ac, 162.0, -240.0, -216.0, 49.0, 16.5, 16.8, segs=22)
    add_cylinder_y(p_ac, 192.0, -216.0, -209.0, 23.0, 18.5, 18.8, segs=6)
    add_cylinder_y(p_ac, 192.0, -219.5, -216.0, 23.0, 15.8, 16.0, segs=20)
    parts.append(p_ac)

    p_grid_cap = MeshPart("20b_GRID_Violet_Cap", "grid_violet")
    add_cylinder_y(p_grid_cap, 192.0, -240.0, -219.0, 23.0, 15.0, 15.0, segs=22)
    add_cylinder_y(p_grid_cap, 192.0, -242.5, -240.0, 23.0, 16.2, 16.0, segs=22)
    parts.append(p_grid_cap)

    # 16. Terminal N: Parafuso de Aterramento (PE Ground Screw on Right Side)
    p_gnd = MeshPart("21_Terminal_N_Ground_PE", "brass")
    add_cylinder_x(p_gnd, 212.0, 222.0, -168.0, -34.0, 6.5, segs=16)
    add_cylinder_x(p_gnd, 222.0, 227.0, -168.0, -34.0, 4.8, segs=6)
    parts.append(p_gnd)

    return parts


def build_hybrid_system_extras() -> List[MeshPart]:
    """
    Build the complete WEG Hybrid Installation peripheral components around the SIW200H M050:
    - WEG High-Voltage Battery (SBW CB050/CB100) positioned below-left (per guide p09)
    - Hybrid AC Panel (QDC) with EPS 220V breaker, GRID 220V breaker, CHNT DDSU666 Smart Meter + CT
    - Mandatory 220V / 127V EPS Transformer (TRAFO) below QDC (per guide p04)
    - Color-coded 3D cables connecting Inverter <-> Battery <-> QDC <-> Meter/CT <-> TRAFO
    """
    parts: List[MeshPart] = []

    # --- A. WEG High-Voltage Battery (SBW CB050/CB100: 470 W x 680 H x 175 D mm) ---
    # Placed below-left of inverter: center at (-220, -760, -15)
    bx, by, bz = -220.0, -760.0, -15.0
    bw, bh, bd = 470.0, 680.0, 175.0

    p_bat_white = MeshPart("22_Battery_WEG_Front_Cover", "chassis_white")
    add_rounded_extrusion_z(p_bat_white, bx, by, bz - 10, bz + bd / 2, bw, bh, 12.0, bevel_front=3.0, segs=8)
    parts.append(p_bat_white)

    p_bat_shell = MeshPart("23_Battery_WEG_Gray_Chassis", "battery_gray_shell")
    add_rounded_extrusion_z(p_bat_shell, bx, by, bz - bd / 2, bz - 8, bw - 4, bh - 4, 10.0, bevel_back=2.0, segs=8)
    # Bottom rubber feet
    for fx in (bx - 185, bx + 185):
        for fz in (bz - 55, bz + 55):
            add_cylinder_y(p_bat_shell, fx, by - bh / 2 - 14, by - bh / 2, fz, 18.0, 20.0, segs=12)
    parts.append(p_bat_shell)

    p_bat_logo = MeshPart("24_Battery_WEG_Logo", "weg_blue")
    add_box(p_bat_logo, bx, by + 165, bz + bd / 2 + 0.8, 72.0, 32.0, 1.2)
    parts.append(p_bat_logo)

    # Right recessed pocket (Power Switch, Ground, PCS COM, DC-, DC+, BMS+SOC LEDs per p05/p07/p08)
    rx = bx + bw / 2
    p_bat_right_bay = MeshPart("25_Battery_Right_Connection_Bay", "hmi_bezel")
    add_box(p_bat_right_bay, rx + 0.5, by + 230, bz, 6.0, 118.0, 124.0)
    parts.append(p_bat_right_bay)

    p_bat_pwr = MeshPart("25b_Battery_Power_Switch", "steel_galvanized")
    add_cylinder_x(p_bat_pwr, rx + 1.0, rx + 8.0, by + 258, bz + 26, 13.0, segs=18)
    parts.append(p_bat_pwr)

    p_bat_pwr_ring = MeshPart("25c_Battery_Power_LED_Ring", "led_blue")
    add_cylinder_x(p_bat_pwr_ring, rx + 2.0, rx + 6.5, by + 258, bz + 26, 15.5, segs=18)
    parts.append(p_bat_pwr_ring)

    p_bat_conns = MeshPart("25d_Battery_DC_Blue_Connectors", "mc4_indigo")
    add_cylinder_x(p_bat_conns, rx + 1.0, rx + 22.0, by + 210, bz - 4, 9.5, segs=16)   # DC-
    add_cylinder_x(p_bat_conns, rx + 1.0, rx + 22.0, by + 210, bz + 34, 9.5, segs=16)  # DC+
    parts.append(p_bat_conns)

    p_bat_pcs = MeshPart("25e_Battery_PCS_BMS_Port", "dark_plastic")
    add_cylinder_x(p_bat_pcs, rx + 1.0, rx + 20.0, by + 210, bz - 40, 12.0, segs=6)    # PCS COM
    parts.append(p_bat_pcs)

    p_bat_soc = MeshPart("25f_Battery_SOC_LEDs", "led_green")
    for idx, lz in enumerate([-32, -10, 6, 22, 38]):  # S + 4 SOC LEDs
        add_cylinder_x(p_bat_soc, rx + 1.0, rx + 4.5, by + 148, bz + lz, 3.2, segs=10)
    parts.append(p_bat_soc)

    # Left recessed pocket (Breather Valve, DC Switch ON, LINK OUT/IN + H2 terminators per p05/p06)
    lx = bx - bw / 2
    p_bat_left_bay = MeshPart("26_Battery_Left_Switch_Bay", "hmi_bezel")
    add_box(p_bat_left_bay, lx - 0.5, by + 230, bz, 6.0, 118.0, 124.0)
    parts.append(p_bat_left_bay)

    p_bat_valve = MeshPart("26b_Battery_Left_Valve", "steel_galvanized")
    add_cylinder_x(p_bat_valve, lx - 8.0, lx - 1.0, by + 258, bz + 34, 15.0, segs=18)
    parts.append(p_bat_valve)

    p_bat_dcsw = MeshPart("26c_Battery_Left_DC_Switch_H2", "dark_plastic")
    add_cylinder_x(p_bat_dcsw, lx - 14.0, lx - 1.0, by + 242, bz - 6, 18.0, segs=18)
    add_box(p_bat_dcsw, lx - 16.0, by + 242, bz - 6, 12.0, 38.0, 12.0)  # Rotary handle ON
    # H2 Loop Terminators in LINK OUT & LINK IN (mandatory for single battery!)
    add_cylinder_x(p_bat_dcsw, lx - 24.0, lx - 1.0, by + 196, bz + 34, 12.5, segs=14)
    add_cylinder_x(p_bat_dcsw, lx - 24.0, lx - 1.0, by + 196, bz - 36, 12.5, segs=14)
    parts.append(p_bat_dcsw)

    # --- B. Hybrid AC Distribution Panel (QDC: EPS 220V + REDE 220V + CHNT DDSU666 Meter + TC) ---
    qx, qy, qz = 365.0, -560.0, -45.0
    p_qdc = MeshPart("27_QDC_Hybrid_AC_Panel", "qdc_box")
    add_rounded_extrusion_z(p_qdc, qx, qy, qz - 48, qz + 48, 310.0, 260.0, 8.0, bevel_front=2.0, segs=6)
    parts.append(p_qdc)

    # DIN-rail breakers (EPS 2P + GRID 2P) + CHNT DDSU666 Smart Meter
    p_brk = MeshPart("28_QDC_Breakers_EPS_GRID", "faceplate_white")
    add_box(p_brk, qx - 95, qy + 20, qz + 58, 36.0, 82.0, 22.0)   # Disjuntor EPS 220V
    add_box(p_brk, qx - 35, qy + 20, qz + 58, 36.0, 82.0, 22.0)   # Disjuntor REDE 220V
    parts.append(p_brk)

    p_brk_toggles = MeshPart("28b_QDC_Breaker_Toggles", "cable_red")
    add_box(p_brk_toggles, qx - 95, qy + 24, qz + 73, 28.0, 12.0, 10.0)
    add_box(p_brk_toggles, qx - 35, qy + 24, qz + 73, 28.0, 12.0, 10.0)
    parts.append(p_brk_toggles)

    # CHNT DDSU666 DIN-Rail Smart Meter (per guide p15!)
    p_meter = MeshPart("29_CHNT_DDSU666_Smart_Meter", "meter_body")
    add_box(p_meter, qx + 48, qy + 18, qz + 62, 54.0, 102.0, 30.0)
    parts.append(p_meter)

    p_meter_blue = MeshPart("29b_CHNT_Meter_Blue_Stripe", "weg_blue")
    add_box(p_meter_blue, qx + 48, qy + 58, qz + 78, 52.0, 12.0, 1.5)
    parts.append(p_meter_blue)

    p_meter_lcd = MeshPart("29c_CHNT_Meter_LCD", "lcd_yellowgreen")
    add_box(p_meter_lcd, qx + 48, qy + 34, qz + 78, 36.0, 18.0, 1.5)
    parts.append(p_meter_lcd)

    # Split-Core Current Transformer (TC) next to meter (per guide p12!)
    p_ct = MeshPart("30_Current_Transformer_TC", "faceplate_white")
    add_box(p_ct, qx + 116, qy + 18, qz + 56, 30.0, 44.0, 26.0)
    parts.append(p_ct)

    # --- C. Mandatory 220V / 127V EPS Transformer (TRAFO per guide p04!) ---
    tx, ty, tz = 365.0, -920.0, -25.0
    p_trafo = MeshPart("31_TRAFO_220V_127V_EPS", "trafo_core")
    add_rounded_extrusion_z(p_trafo, tx, ty, tz - 68, tz + 68, 220.0, 210.0, 8.0, bevel_front=2.0, segs=6)
    # Mounting feet
    add_box(p_trafo, tx, ty - 110, tz, 250.0, 10.0, 120.0)
    parts.append(p_trafo)

    p_trafo_badge = MeshPart("31b_TRAFO_Label_Plate", "cable_orange")
    add_box(p_trafo_badge, tx, ty + 35, tz + 69.5, 130.0, 34.0, 1.5)
    parts.append(p_trafo_badge)

    # --- D. Color-Coded 3D Cabling ---
    # 1) Battery DC+ (Red) Inverter D (+42) -> Battery right DC+
    p_c_red = MeshPart("32_Cables_DC_Positive_and_Phase", "cable_red")
    add_tube_polyline(p_c_red, [
        (-67, -242, 49), (-67, -525, 49), (-42, -550, 36), (rx + 36, by + 210, bz + 34), (rx + 18, by + 210, bz + 34)
    ], radius=4.8, segs=10)
    # PV1 & PV2 positive leads stub
    add_tube_polyline(p_c_red, [(-125, -242, 49), (-125, -310, 49), (-230, -340, -60)], radius=3.8, segs=8)
    add_tube_polyline(p_c_red, [(-96, -242, 49), (-96, -320, 49), (-230, -355, -60)], radius=3.8, segs=8)
    # EPS Phase (Red) Inverter EPS (162, 49) -> QDC EPS Breaker -> TRAFO
    add_tube_polyline(p_c_red, [
        (162, -240, 49), (162, -380, 49), (qx - 95, -400, -10), (qx - 95, qy + 130, -10)
    ], radius=4.5, segs=10)
    add_tube_polyline(p_c_red, [
        (qx - 95, qy - 130, -15), (qx - 95, ty + 105, -15)
    ], radius=4.5, segs=10)
    parts.append(p_c_red)

    # 2) Battery DC- (Black) & BMS CAN (Black) + PV negative leads
    p_c_blk = MeshPart("33_Cables_DC_Negative_and_BMS", "dark_plastic")
    add_tube_polyline(p_c_blk, [
        (-67, -242, 21), (-67, -538, 21), (-28, -558, 6), (rx + 36, by + 210, bz - 4), (rx + 18, by + 210, bz - 4)
    ], radius=4.8, segs=10)
    # BMS CAN cable Inverter BMS (10, 51) -> Battery right PCS COM
    add_tube_polyline(p_c_blk, [
        (10, -229, 51), (10, -552, 51), (rx + 46, by + 210, bz - 40), (rx + 18, by + 210, bz - 40)
    ], radius=4.0, segs=10)
    # PV1 & PV2 negative stubs
    add_tube_polyline(p_c_blk, [(-125, -242, 21), (-125, -310, 21), (-230, -340, -72)], radius=3.8, segs=8)
    add_tube_polyline(p_c_blk, [(-96, -242, 21), (-96, -320, 21), (-230, -355, -72)], radius=3.8, segs=8)
    parts.append(p_c_blk)

    # 3) AC GRID / Neutral Blue Cable (Inverter GRID 192, 23 -> QDC GRID Breaker -> Meter)
    p_c_blue = MeshPart("34_Cables_AC_Grid_Neutral", "cable_blue")
    add_tube_polyline(p_c_blue, [
        (192, -242, 23), (192, -370, 23), (qx - 35, -395, -10), (qx - 35, qy + 130, -10)
    ], radius=4.8, segs=10)
    add_tube_polyline(p_c_blue, [
        (qx - 82, qy - 130, -22), (qx - 82, ty + 105, -22)
    ], radius=4.5, segs=10)
    parts.append(p_c_blue)

    # 4) RS485 / CT Communication Cable (Orange: Inverter METER/CT/RS485 -26, 34 -> CHNT Smart Meter)
    p_c_rs485 = MeshPart("35_Cable_RS485_Meter_CT", "cable_orange")
    add_tube_polyline(p_c_rs485, [
        (-26, -231, 34), (-26, -340, 34), (qx + 48, -350, -20), (qx + 48, qy + 130, -20)
    ], radius=3.2, segs=8)
    parts.append(p_c_rs485)

    # 5) Protective Earth Grounding PE (Green-Yellow per guide p08 & p09!)
    p_c_pe = MeshPart("36_Cables_Ground_PE", "cable_ground")
    # Inverter N right ground screw down to wall ground bus
    add_tube_polyline(p_c_pe, [
        (224, -168, -34), (242, -168, -68), (242, -420, -68)
    ], radius=3.6, segs=8)
    # Battery right ground terminal down along right corner edge (just like p09!)
    add_tube_polyline(p_c_pe, [
        (rx + 4, by + 260, bz - 40), (rx + 14, by + 245, bz - 40), (rx + 14, by - bh / 2 + 12, bz - 40)
    ], radius=3.6, segs=8)
    parts.append(p_c_pe)

    return parts


def build_backup_clean_extras() -> List[MeshPart]:
    """
    Build the clean Backup Mode peripheral assembly (1 WEG HV Battery + clean 2-breaker AC panel).
    Strictly excludes: TRAFO 220V/127V, CHNT DDSU666 Smart Meter, CT clamp (TC), and RS485 meter cable.
    """
    parts: List[MeshPart] = []

    # --- A. WEG High-Voltage Battery (SBW CB050/CB100: 470 W x 680 H x 175 D mm) ---
    bx, by, bz = -220.0, -760.0, -15.0
    bw, bh, bd = 470.0, 680.0, 175.0

    p_bat_white = MeshPart("22_Battery_WEG_Front_Cover", "chassis_white")
    add_rounded_extrusion_z(p_bat_white, bx, by, bz - 10, bz + bd / 2, bw, bh, 12.0, bevel_front=3.0, segs=8)
    parts.append(p_bat_white)

    p_bat_shell = MeshPart("23_Battery_WEG_Gray_Chassis", "battery_gray_shell")
    add_rounded_extrusion_z(p_bat_shell, bx, by, bz - bd / 2, bz - 8, bw - 4, bh - 4, 10.0, bevel_back=2.0, segs=8)
    for fx in (bx - 185, bx + 185):
        for fz in (bz - 55, bz + 55):
            add_cylinder_y(p_bat_shell, fx, by - bh / 2 - 14, by - bh / 2, fz, 18.0, 20.0, segs=12)
    parts.append(p_bat_shell)

    p_bat_logo = MeshPart("24_Battery_WEG_Logo", "weg_blue")
    add_box(p_bat_logo, bx, by + 165, bz + bd / 2 + 0.8, 72.0, 32.0, 1.2)
    parts.append(p_bat_logo)

    # Right recessed pocket (Power Switch, Ground, PCS COM, DC-, DC+, S + 4 SOC LEDs)
    rx = bx + bw / 2
    p_bat_right_bay = MeshPart("25_Battery_Right_Connection_Bay", "hmi_bezel")
    add_box(p_bat_right_bay, rx + 0.5, by + 230, bz, 6.0, 118.0, 124.0)
    parts.append(p_bat_right_bay)

    p_bat_pwr = MeshPart("25b_Battery_Power_Switch", "steel_galvanized")
    add_cylinder_x(p_bat_pwr, rx + 1.0, rx + 8.0, by + 258, bz + 26, 13.0, segs=18)
    parts.append(p_bat_pwr)

    p_bat_pwr_ring = MeshPart("25c_Battery_Power_LED_Ring", "led_blue")
    add_cylinder_x(p_bat_pwr_ring, rx + 2.0, rx + 6.5, by + 258, bz + 26, 15.5, segs=18)
    parts.append(p_bat_pwr_ring)

    p_bat_conns = MeshPart("25d_Battery_DC_Blue_Connectors", "mc4_indigo")
    add_cylinder_x(p_bat_conns, rx + 1.0, rx + 22.0, by + 210, bz - 4, 9.5, segs=16)   # DC-
    add_cylinder_x(p_bat_conns, rx + 1.0, rx + 22.0, by + 210, bz + 34, 9.5, segs=16)  # DC+
    parts.append(p_bat_conns)

    p_bat_pcs = MeshPart("25e_Battery_PCS_BMS_Port", "dark_plastic")
    add_cylinder_x(p_bat_pcs, rx + 1.0, rx + 20.0, by + 210, bz - 40, 12.0, segs=6)    # PCS COM
    parts.append(p_bat_pcs)

    p_bat_soc = MeshPart("25f_Battery_SOC_LEDs", "led_green")
    for lz in (-32, -10, 6, 22, 38):
        add_cylinder_x(p_bat_soc, rx + 1.0, rx + 4.5, by + 148, bz + lz, 3.2, segs=10)
    parts.append(p_bat_soc)

    # Left recessed pocket (Breather Valve, DC Switch ON, LINK OUT/IN + 2 mandatory H2 terminators)
    lx = bx - bw / 2
    p_bat_left_bay = MeshPart("26_Battery_Left_Switch_Bay", "hmi_bezel")
    add_box(p_bat_left_bay, lx - 0.5, by + 230, bz, 6.0, 118.0, 124.0)
    parts.append(p_bat_left_bay)

    p_bat_valve = MeshPart("26b_Battery_Left_Valve", "steel_galvanized")
    add_cylinder_x(p_bat_valve, lx - 8.0, lx - 1.0, by + 258, bz + 34, 15.0, segs=18)
    parts.append(p_bat_valve)

    p_bat_dcsw = MeshPart("26c_Battery_Left_DC_Switch", "dark_plastic")
    add_cylinder_x(p_bat_dcsw, lx - 14.0, lx - 1.0, by + 242, bz - 6, 18.0, segs=18)
    add_box(p_bat_dcsw, lx - 16.0, by + 242, bz - 6, 12.0, 38.0, 12.0)
    parts.append(p_bat_dcsw)

    p_bat_h2 = MeshPart("26d_Battery_H2_Terminators_LINK_IN_OUT", "dark_plastic")
    add_cylinder_x(p_bat_h2, lx - 24.0, lx - 1.0, by + 196, bz + 34, 12.5, segs=14)
    add_cylinder_x(p_bat_h2, lx - 24.0, lx - 1.0, by + 196, bz - 36, 12.5, segs=14)
    parts.append(p_bat_h2)

    # --- B. Clean Backup AC Panel (ONLY EPS 220V + REDE 220V 63A breakers — NO Meter, NO TC, NO TRAFO) ---
    qx, qy, qz = 345.0, -560.0, -45.0
    p_qdc = MeshPart("27_QDC_Backup_Limpo", "qdc_box")
    add_rounded_extrusion_z(p_qdc, qx, qy, qz - 48, qz + 48, 220.0, 210.0, 8.0, bevel_front=2.0, segs=6)
    parts.append(p_qdc)

    p_brk = MeshPart("28_QDC_Breakers_EPS_REDE_63A", "faceplate_white")
    add_box(p_brk, qx - 42, qy - 5, qz + 58, 38.0, 86.0, 22.0)   # Disjuntor EPS 220V
    add_box(p_brk, qx + 42, qy - 5, qz + 58, 38.0, 86.0, 22.0)   # Disjuntor REDE 220V (63 A)
    parts.append(p_brk)

    p_brk_toggles = MeshPart("28b_QDC_Breaker_Toggles", "cable_red")
    add_box(p_brk_toggles, qx - 42, qy - 1, qz + 73, 30.0, 12.0, 10.0)
    add_box(p_brk_toggles, qx + 42, qy - 1, qz + 73, 30.0, 12.0, 10.0)
    parts.append(p_brk_toggles)

    # --- C. Clean 3D Cabling (NO RS485 meter cable, NO TRAFO cables) ---
    p_c_red = MeshPart("29_Cables_DC_Pos_and_EPS_Phase", "cable_red")
    # BAT+ (8 AWG red) Inverter BAT ( -67, 49 ) -> Battery DC+
    add_tube_polyline(p_c_red, [
        (-67, -242, 49), (-67, -525, 49), (-42, -550, 36), (rx + 36, by + 210, bz + 34), (rx + 18, by + 210, bz + 34)
    ], radius=4.8, segs=10)
    # PV1 & PV2 positive (12 AWG red)
    add_tube_polyline(p_c_red, [(-125, -242, 49), (-125, -310, 49), (-230, -340, -60)], radius=3.8, segs=8)
    add_tube_polyline(p_c_red, [(-96, -242, 49), (-96, -320, 49), (-230, -355, -60)], radius=3.8, segs=8)
    # EPS 220V Phase (6 mm² red) Inverter EPS (162, 49) -> QDC EPS breaker
    add_tube_polyline(p_c_red, [
        (162, -240, 49), (162, -378, 49), (qx - 42, -398, -10), (qx - 42, qy + 105, -10)
    ], radius=4.5, segs=10)
    # REDE 220V Phase (8-10 mm² red) Inverter GRID (192, 23) -> QDC REDE 63A breaker
    add_tube_polyline(p_c_red, [
        (187, -242, 23), (187, -365, 23), (qx + 36, -385, -10), (qx + 36, qy + 105, -10)
    ], radius=4.8, segs=10)
    parts.append(p_c_red)

    p_c_blk = MeshPart("30_Cables_DC_Neg_PV_Neg_and_BMS", "dark_plastic")
    # BAT- (8 AWG black) Inverter BAT ( -67, 21 ) -> Battery DC-
    add_tube_polyline(p_c_blk, [
        (-67, -242, 21), (-67, -538, 21), (-28, -558, 6), (rx + 36, by + 210, bz - 4), (rx + 18, by + 210, bz - 4)
    ], radius=4.8, segs=10)
    # BMS CAN Inverter BMS (10, 51) -> Battery PCS COM
    add_tube_polyline(p_c_blk, [
        (10, -229, 51), (10, -552, 51), (rx + 46, by + 210, bz - 40), (rx + 18, by + 210, bz - 40)
    ], radius=4.0, segs=10)
    # PV1 & PV2 negative (12 AWG black)
    add_tube_polyline(p_c_blk, [(-125, -242, 21), (-125, -310, 21), (-230, -340, -72)], radius=3.8, segs=8)
    add_tube_polyline(p_c_blk, [(-96, -242, 21), (-96, -320, 21), (-230, -355, -72)], radius=3.8, segs=8)
    parts.append(p_c_blk)

    p_c_blue = MeshPart("31_Cables_AC_EPS_and_REDE_Neutral", "cable_blue")
    # EPS 220V Neutral / Phase 2 (6 mm² blue)
    add_tube_polyline(p_c_blue, [
        (168, -240, 44), (168, -388, 44), (qx - 30, -408, -22), (qx - 30, qy + 105, -22)
    ], radius=4.4, segs=10)
    # REDE 220V Neutral / Phase 2 (8-10 mm² blue)
    add_tube_polyline(p_c_blue, [
        (197, -242, 19), (197, -374, 19), (qx + 48, -395, -22), (qx + 48, qy + 105, -22)
    ], radius=4.8, segs=10)
    parts.append(p_c_blue)

    p_c_pe = MeshPart("32_Cables_Ground_PE", "cable_ground")
    add_tube_polyline(p_c_pe, [
        (224, -168, -34), (242, -168, -68), (242, -420, -68)
    ], radius=3.6, segs=8)
    add_tube_polyline(p_c_pe, [
        (rx + 4, by + 260, bz - 40), (rx + 14, by + 245, bz - 40), (rx + 14, by - bh / 2 + 12, bz - 40)
    ], radius=3.6, segs=8)
    parts.append(p_c_pe)

    return parts


def export_stl(parts: List[MeshPart], path: str):
    total_tris = sum(len(p.indices) // 3 for p in parts)
    with open(path, "wb") as f:
        header = b"WEG SIW200H M050 W00 3D Model (units: mm)".ljust(80, b"\x00")
        f.write(header[:80])
        f.write(struct.pack("<I", total_tris))
        for p in parts:
            verts, idxs = p.vertices, p.indices
            for t in range(0, len(idxs), 3):
                v0, v1, v2 = verts[idxs[t]], verts[idxs[t + 1]], verts[idxs[t + 2]]
                ux, uy, uz = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
                vx, vy, vz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
                nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
                ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                f.write(struct.pack(
                    "<12fH",
                    nx / ln, ny / ln, nz / ln,
                    v0[0], v0[1], v0[2],
                    v1[0], v1[1], v1[2],
                    v2[0], v2[1], v2[2],
                    0,
                ))


def export_obj(materials: Dict[str, Material], parts: List[MeshPart], obj_path: str):
    mtl_path = os.path.splitext(obj_path)[0] + ".mtl"
    mtl_name = os.path.basename(mtl_path)
    with open(mtl_path, "w", encoding="utf-8") as fm:
        fm.write("# WEG SIW200H M050 W00 Hybrid System Materials\n")
        for m in materials.values():
            r, g, b, a = m.rgba
            fm.write(f"\nnewmtl {m.name}\n")
            fm.write(f"Ka {r*0.2:.4f} {g*0.2:.4f} {b*0.2:.4f}\n")
            fm.write(f"Kd {r:.4f} {g:.4f} {b:.4f}\n")
            spec = 0.25 + 0.65 * (1.0 - m.roughness)
            fm.write(f"Ks {spec:.4f} {spec:.4f} {spec:.4f}\n")
            fm.write(f"Ns {max(8.0, (1.0 - m.roughness) * 180.0):.1f}\n")
            fm.write(f"d {a:.4f}\nillum 2\n")

    v_offset = 1
    with open(obj_path, "w", encoding="utf-8") as fo:
        fo.write("# WEG SIW200H M050 W00 3D Model (units: mm)\n")
        fo.write(f"mtllib {mtl_name}\n")
        for p in parts:
            fo.write(f"\ng {p.name}\nusemtl {p.material}\n")
            for vx, vy, vz in p.vertices:
                fo.write(f"v {vx:.3f} {vy:.3f} {vz:.3f}\n")
            for nx, ny, nz in p.normals:
                fo.write(f"vn {nx:.5f} {ny:.5f} {nz:.5f}\n")
            for t in range(0, len(p.indices), 3):
                i0, i1, i2 = p.indices[t] + v_offset, p.indices[t + 1] + v_offset, p.indices[t + 2] + v_offset
                fo.write(f"f {i0}//{i0} {i1}//{i1} {i2}//{i2}\n")
            v_offset += len(p.vertices)


def export_glb(materials: Dict[str, Material], parts: List[MeshPart], glb_path: str):
    scale = 0.001
    mat_list = list(materials.values())
    mat_index = {m.name: idx for idx, m in enumerate(mat_list)}
    gltf_materials = [
        {
            "name": m.name,
            "pbrMetallicRoughness": {
                "baseColorFactor": list(m.rgba),
                "metallicFactor": m.metallic,
                "roughnessFactor": m.roughness,
            },
        }
        for m in mat_list
    ]

    bin_chunks = bytearray()
    buffer_views, accessors, meshes, nodes = [], [], [], []

    def append_buffer(data: bytes, target: int = None) -> int:
        while len(bin_chunks) % 4 != 0:
            bin_chunks.append(0)
        offset = len(bin_chunks)
        bin_chunks.extend(data)
        bv = {"buffer": 0, "byteOffset": offset, "byteLength": len(data)}
        if target is not None:
            bv["target"] = target
        buffer_views.append(bv)
        return len(buffer_views) - 1

    for p in parts:
        if not p.indices:
            continue
        pos_bytes, nrm_bytes = bytearray(), bytearray()
        min_v, max_v = [float("inf")] * 3, [float("-inf")] * 3
        for (vx, vy, vz), (nx, ny, nz) in zip(p.vertices, p.normals):
            sx, sy, sz = vx * scale, vy * scale, vz * scale
            pos_bytes.extend(struct.pack("<3f", sx, sy, sz))
            nrm_bytes.extend(struct.pack("<3f", nx, ny, nz))
            min_v[0], min_v[1], min_v[2] = min(min_v[0], sx), min(min_v[1], sy), min(min_v[2], sz)
            max_v[0], max_v[1], max_v[2] = max(max_v[0], sx), max(max_v[1], sy), max(max_v[2], sz)

        idx_bytes = bytearray()
        for idx in p.indices:
            idx_bytes.extend(struct.pack("<I", idx))

        bv_pos = append_buffer(bytes(pos_bytes), 34962)
        bv_nrm = append_buffer(bytes(nrm_bytes), 34962)
        bv_idx = append_buffer(bytes(idx_bytes), 34963)

        acc_pos = len(accessors)
        accessors.append({"bufferView": bv_pos, "componentType": 5126, "count": len(p.vertices), "type": "VEC3", "min": min_v, "max": max_v})
        acc_nrm = len(accessors)
        accessors.append({"bufferView": bv_nrm, "componentType": 5126, "count": len(p.normals), "type": "VEC3"})
        acc_idx = len(accessors)
        accessors.append({"bufferView": bv_idx, "componentType": 5125, "count": len(p.indices), "type": "SCALAR"})

        mesh_idx = len(meshes)
        meshes.append({"name": p.name, "primitives": [{"attributes": {"POSITION": acc_pos, "NORMAL": acc_nrm}, "indices": acc_idx, "material": mat_index[p.material]}]})
        nodes.append({"name": p.name, "mesh": mesh_idx})

    while len(bin_chunks) % 4 != 0:
        bin_chunks.append(0)

    root_node = len(nodes)
    nodes.append({"name": os.path.splitext(os.path.basename(glb_path))[0], "children": list(range(root_node))})

    gltf = {
        "asset": {"version": "2.0", "generator": "WEG SIW200H M050 Hybrid CAD Generator"},
        "scene": 0,
        "scenes": [{"name": "SIW200H_M050", "nodes": [root_node]}],
        "nodes": nodes,
        "meshes": meshes,
        "materials": gltf_materials,
        "bufferViews": buffer_views,
        "accessors": accessors,
        "buffers": [{"byteLength": len(bin_chunks)}],
    }

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_chunks)
    with open(glb_path, "wb") as f:
        f.write(struct.pack("<3I", 0x46546C67, 2, total_len))
        f.write(struct.pack("<2I", len(json_bytes), 0x4E4F534A))
        f.write(json_bytes)
        f.write(struct.pack("<2I", len(bin_chunks), 0x004E4942))
        f.write(bin_chunks)


def main():
    out_dir = "/home/antigravity/siw200h_m050_3d"
    os.makedirs(out_dir, exist_ok=True)
    materials = get_materials()

    inv_parts = build_inverter_parts()
    hybrid_parts = inv_parts + build_hybrid_system_extras()
    backup_parts = inv_parts + build_backup_clean_extras()

    for prefix, plist in [
        ("WEG_SIW200H_M050", inv_parts),
        ("WEG_SIW200H_M050_Sistema_Hibrido", hybrid_parts),
        ("WEG_SIW200H_M050_Modo_Backup", backup_parts),
    ]:
        stl_p = os.path.join(out_dir, f"{prefix}.stl")
        obj_p = os.path.join(out_dir, f"{prefix}.obj")
        glb_p = os.path.join(out_dir, f"{prefix}.glb")
        export_stl(plist, stl_p)
        export_obj(materials, plist, obj_p)
        export_glb(materials, plist, glb_p)
        tris = sum(len(p.indices) // 3 for p in plist)
        print(f"{prefix}: {len(plist)} parts | {tris} tris | GLB {os.path.getsize(glb_p)/1024:.1f} KB | STL {os.path.getsize(stl_p)/1024:.1f} KB")


if __name__ == "__main__":
    main()
