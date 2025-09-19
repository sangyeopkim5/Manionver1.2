from __future__ import annotations
import os, json, math, numpy as np
from manim import *

from .angle_rules import make_angle_inner, make_angle_outer, measured_inner_deg, measured_outer_deg, label_dual
from .planner import load_spec, plan_and_solve, scale_into_box

# --- 방향 해석기 ---
DIR_MAP = {
    "UP": UP, "DOWN": DOWN, "LEFT": LEFT, "RIGHT": RIGHT,
    "UL": UL, "UR": UR, "DL": DL, "DR": DR,
    "CENTER": ORIGIN, "ORIGIN": ORIGIN,
}
def resolve_dir(val):
    """point_labels 값이 문자열/리스트/넘파이여도 안전하게 방향 벡터로 변환"""
    if isinstance(val, str):
        return DIR_MAP.get(val.upper(), UP)
    if isinstance(val, (list, tuple, np.ndarray)):
        arr = np.array(val, dtype=float).reshape(-1)
        if arr.size == 2:
            return np.array([arr[0], arr[1], 0.0], dtype=float)
        if arr.size == 3:
            return arr.astype(float)
    return UP  # 기본값


class GeometryScene(Scene):
    def construct(self):
        # 1) spec.json 로드
        spec_path = os.environ.get("GEOM_SPEC", "").strip()
        if not spec_path:
            raise RuntimeError("환경변수 GEOM_SPEC에 스펙 JSON 경로를 넣어 주세요.")
        spec = load_spec(spec_path)

        # 2) 좌표 산출
        pts = plan_and_solve(spec)
        pts, _ = scale_into_box(pts, spec["box"])

        # 3) 테두리 폴리곤
        order = spec.get("border_order", [])
        if order:
            border = Polygon(*[pts[k] for k in order], color=BLUE)
            self.play(Create(border))

        # 4) extras 시각화
        for ex in spec.get("extras", []):
            etype = ex.get("type")
            if etype == "seg":
                p, q = pts[ex["from"]], pts[ex["to"]]
                self.play(Create(Line(p, q, color=WHITE, stroke_width=3)))

            elif etype == "len_label":
                p, q = pts[ex["from"]], pts[ex["to"]]
                text = MathTex(ex["text"]).scale(0.8)
                offset = np.array(ex.get("offset", [0, 0, 0]), dtype=float)
                text.move_to((p + q) / 2 + offset)
                self.play(FadeIn(text))

            elif etype == "angle":
                # === Angle with inner/outer mode + measured comparison ===
                V = pts[ex["apex"]]
                P = pts[ex["p"]]
                Q = pts[ex["q"]]

                radius = ex.get("radius", 0.55)
                color = ex.get("color", YELLOW)
                stroke = ex.get("stroke", 3)
                opacity = ex.get("opacity", 0.7)
                mode = ex.get("mode", "inner").lower()
                show_measured = ex.get("show_measured", True)
                as_text = ex.get("as_text", False)

                if mode == "outer":
                    l1, l2, arc = make_angle_outer(V, P, Q, radius=radius, color=color,
                                                   stroke_width=stroke, opacity=opacity)
                    measured = measured_outer_deg(V, P, Q)
                else:
                    l1, l2, arc = make_angle_inner(V, P, Q, radius=radius, color=color,
                                                   stroke_width=stroke, opacity=opacity)
                    measured = measured_inner_deg(V, P, Q)

                given = ex.get("deg", None)
                lbl = label_dual(V, arc, given_deg=given, measured_deg=measured,
                                 show_measured=show_measured, as_text=as_text, color=color)

                self.play(Create(l1), Create(l2), Create(arc), Write(lbl))

            elif etype == "right_angle":
                p1, p2, p3 = pts[ex["p1"]], pts[ex["p2"]], pts[ex["p3"]]
                length = ex.get("length", 0.3)
                right_marker = RightAngle(Line(p2, p1), Line(p2, p3), length=length)
                self.play(Create(right_marker))

            elif etype == "arc":
                center = pts[ex["center"]]
                start = pts[ex["start"]]
                end = pts[ex["end"]]
                r = ex["radius"]
                theta1 = math.atan2(start[1] - center[1], start[0] - center[0])
                theta2 = math.atan2(end[1] - center[1], end[0] - center[0])
                arc = Arc(
                    radius=r,
                    start_angle=theta1,
                    angle=theta2 - theta1,
                    arc_center=center,
                    color=ex.get("color", WHITE)
                )
                self.play(Create(arc))

            elif etype == "text":
                pos = ex.get("at", "CENTER")
                content = ex.get("content", "")
                text = Text(content, font_size=ex.get("scale", 0.9) * 36)
                text.move_to(resolve_dir(pos))
                self.play(FadeIn(text))

        # 5) 점 라벨
        for name, where in spec.get("point_labels", {}).items():
            label = Text(name, font_size=28)
            label.next_to(Dot(pts[name]), resolve_dir(where), buff=0.12)
            self.add(label)

        self.wait()
