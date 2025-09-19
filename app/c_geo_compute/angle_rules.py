from __future__ import annotations
import numpy as np
from manim import *

from .geom_utils import unit

# ===== 각도 계산 보조 =====
def _ang(v):
    return float(np.arctan2(v[1], v[0]))

def _ccw_delta(a, b):
    """a→b CCW 각도차 [0,2π)"""
    return (b - a) % (2 * np.pi)

def inner_order(V, P, Q):
    """V를 기준으로 P,Q 중 CCW로 가까운 쪽을 P1,P2로 정렬"""
    aP = _ang(P - V); aQ = _ang(Q - V)
    d = _ccw_delta(aP, aQ)
    return (P, Q) if d <= np.pi else (Q, P)

# ===== 각도 생성기 =====
def make_angle_inner(V, P, Q, radius=0.5, color=YELLOW, stroke_width=3, opacity=0.7):
    """내각 호 + 두 선분 생성"""
    P1, P2 = inner_order(V, P, Q)
    l1 = Line(V, P1, stroke_width=stroke_width, color=color).set_opacity(opacity)
    l2 = Line(V, P2, stroke_width=stroke_width, color=color).set_opacity(opacity)
    arc = Angle(l1, l2, radius=radius, color=color)  # inner
    return l1, l2, arc

def make_angle_outer(V, P, Q, radius=0.5, color=YELLOW, stroke_width=3, opacity=0.7):
    """외각 호 + 두 선분 생성"""
    P1, P2 = inner_order(V, P, Q)
    l1 = Line(V, P1, stroke_width=stroke_width, color=color).set_opacity(opacity)
    l2 = Line(V, P2, stroke_width=stroke_width, color=color).set_opacity(opacity)
    arc = Angle(l1, l2, radius=radius, color=color, other_angle=True)
    return l1, l2, arc

# ===== 각도 측정기 =====
def measured_inner_deg(V, P, Q):
    aP = _ang(P - V); aQ = _ang(Q - V)
    d = _ccw_delta(aP, aQ)
    return np.degrees(d if d <= np.pi else 2 * np.pi - d)

def measured_outer_deg(V, P, Q):
    return 360.0 - measured_inner_deg(V, P, Q)

# ===== 라벨 생성기 =====
def label_dual(apex, arc, given_deg=None, measured_deg=None, scale=0.9,
               show_measured=True, as_text=False, color=WHITE):
    """
    주어진 각/측정 각도 라벨 생성
    given_deg: 문제에서 제시된 각 (deg)
    measured_deg: 계산된 각 (deg)
    show_measured: True면 양쪽 모두 표시, False면 given_deg만 표시
    as_text: True면 일반 Text, False면 MathTex
    """
    if given_deg is None and measured_deg is None:
        content = "?"
    elif given_deg is not None and measured_deg is not None and show_measured:
        content = rf"{given_deg:.0f}^\circ / {measured_deg:.1f}^\circ"
    elif given_deg is not None:
        content = rf"{given_deg:.0f}^\circ"
    else:
        content = rf"{measured_deg:.1f}^\circ"

    label_obj = Text(content, font_size=scale * 36, color=color) if as_text \
                else MathTex(content, color=color).scale(scale)

    return label_obj.move_to(arc.point_from_proportion(0.55))
