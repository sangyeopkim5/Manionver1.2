from __future__ import annotations
import numpy as np

from .geom_utils import v3, unit, rotate, seg_x, area_signed, diag_cross_inside


# === A1: 기준선 AD + 대각선 길이 AC/BD + 각 ∠DAC, ∠ADB ======================
def solve_quad_diaglen_ang(A, D, theta_A_deg, theta_D_deg, AC_len, BD_len):
    """
    기준선 AD, 대각선 길이 AC, BD와 각도 DAC/ADB를 이용하여 사각형 해석.
    4브랜치(±θ_A × ±θ_D) 중 단순/CCW/대각교차 내부 조건을 만족하는 해를 반환.
    """
    uAD = unit(D - A)
    uDA = -uAD
    thA = np.deg2rad(theta_A_deg)
    thD = np.deg2rad(theta_D_deg)

    for sA in (+1, -1):
        for sD in (+1, -1):
            C = A + rotate(uAD, sA * thA) * AC_len
            B = D + rotate(uDA, sD * thD) * BD_len
            # 1) 교차/겹침 금지
            if seg_x(A, B, C, D) or seg_x(B, C, A, D):
                continue
            # 2) CCW(양수 면적)
            if area_signed([A, B, C, D]) <= 0:
                continue
            # 3) 대각선 교차 내부
            if not diag_cross_inside(A, B, C, D):
                continue
            return dict(A=A, B=B, C=C, D=D)
    return None


# === S1: 정사각형 + ∠ADE (또는 AE 길이/각도) =========================
def solve_square_with_ADE(side, angle_ADE_deg, AE_len=None):
    """
    정사각형 ABCD 생성 후, ∠ADE=주어진각을 만족하는 점 E 위치를 계산.
    AE_len을 지정하지 않으면 side*0.75로 기본 설정.
    """
    A = v3(0, 0)
    D = v3(side, 0)
    B = v3(0, -side)
    C = v3(side, -side)

    theta = np.deg2rad(angle_ADE_deg)
    AD = D - A
    if AE_len is None:
        AE_len = 0.75 * side  # 기본: 교재형 예시
    E = A + rotate(AD / np.linalg.norm(AD), theta) * AE_len
    return dict(A=A, B=B, C=C, D=D, E=E)


# === T1: 삼각형 Solver (SSS, SAS, ASA) ==============================
def solve_triangle_SSS(AB, BC, CA):
    """
    세 변의 길이로 삼각형 좌표 계산 (A 원점, AB x축).
    """
    A = v3(0, 0)
    B = v3(AB, 0)
    # 코사인 법칙으로 각 A 구하기
    cosA = (AB**2 + CA**2 - BC**2) / (2 * AB * CA)
    cosA = max(min(cosA, 1), -1)
    angleA = np.arccos(cosA)
    C = A + rotate(unit(B - A), angleA) * CA
    return dict(A=A, B=B, C=C)


def solve_triangle_SAS(AB, angle_A, AC):
    """
    두 변(AB, AC)과 끼인각(A)으로 삼각형 좌표 계산.
    """
    A = v3(0, 0)
    B = v3(AB, 0)
    angleA = np.deg2rad(angle_A)
    C = A + rotate(unit(B - A), angleA) * AC
    return dict(A=A, B=B, C=C)


# === Q1: 일반 사각형 Solver ========================================
def solve_quadrilateral_from_sides(border_order, lengths):
    """
    단순 사변형: 4변 길이만으로 대략 배치.
    (내부각이나 대각선 없으면 임의 CCW 형태로 생성)
    """
    # 매우 단순한 heuristic (실제 문제에서는 각도/대각선 필요)
    AB, BC, CD, DA = [lengths.get(seg, 1.0) for seg in ["AB", "BC", "CD", "DA"]]
    A = v3(0, 0)
    B = v3(AB, 0)
    C = v3(AB, BC)
    D = v3(0, BC)
    return dict(A=A, B=B, C=C, D=D)


# === P1: 일반 다각형 Solver =========================================
def solve_polygon_from_sides(border_order, lengths):
    """
    n각형 border_order에 따라 대략적 좌표 배치.
    단순 regular polygon 근사 (길이가 같으면 정다각형)
    """
    n = len(border_order)
    R = lengths.get("R", 1.0)  # 반지름 지정 가능
    pts = {}
    for i, name in enumerate(border_order):
        theta = 2 * np.pi * i / n
        pts[name] = v3(R * np.cos(theta), R * np.sin(theta))
    return pts


# === C1: 원 Solver ==================================================
def solve_circle_case(center="O", radius=5.0, tangent_points=None):
    pts = {center: v3(0, 0)}
    if tangent_points:
        for p in tangent_points:
            pts[p] = v3(radius, 0.0)
    return pts
