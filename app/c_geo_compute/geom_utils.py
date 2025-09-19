from __future__ import annotations
import numpy as np, math

EPS = 1e-9

# ===== 벡터/기초 연산 =====

def v3(x, y, z=0.0):
    return np.array([float(x), float(y), float(z)], dtype=float)

def unit(v):
    n = np.linalg.norm(v[:2]) + 1e-12
    return np.array([v[0]/n, v[1]/n, 0.0])

def rotate(v, ang_rad):
    """벡터 v를 rad만큼 회전"""
    c, s = np.cos(ang_rad), np.sin(ang_rad)
    R = np.array([[c, -s, 0.0],[s, c, 0.0],[0.0, 0.0, 1.0]])
    return (R @ np.array(v).reshape(3,1)).ravel()

def orient2d(a,b,c):
    ax,ay=a[:2]; bx,by=b[:2]; cx,cy=c[:2]
    return (bx-ax)*(cy-ay) - (by-ay)*(cx-ax)  # >0이면 CCW

def on_seg(a,b,p):
    ax,ay=a[:2]; bx,by=b[:2]; px,py=p[:2]
    return (min(ax,bx)-EPS<=px<=max(ax,bx)+EPS) and (min(ay,by)-EPS<=py<=max(ay,by)+EPS)

def seg_x(p1,p2,p3,p4):
    o1=orient2d(p1,p2,p3); o2=orient2d(p1,p2,p4); o3=orient2d(p3,p4,p1); o4=orient2d(p3,p4,p2)
    if (o1*o2<-EPS) and (o3*o4<-EPS): return True
    if abs(o1)<=EPS and on_seg(p1,p2,p3): return True
    if abs(o2)<=EPS and on_seg(p1,p2,p4): return True
    if abs(o3)<=EPS and on_seg(p3,p4,p1): return True
    if abs(o4)<=EPS and on_seg(p3,p4,p2): return True
    return False

def area_signed(poly):
    """poly: list of points, CCW면 양수"""
    P=np.array(poly, float)
    x=P[:,0]; y=P[:,1]
    return 0.5*float(np.dot(x, np.roll(y,-1)) - np.dot(y, np.roll(x,-1)))

def ensure_ccw(*pts):
    """사각형 순서 CCW 보정"""
    return pts if area_signed(pts)>0 else (pts[0], pts[3], pts[2], pts[1])

def diag_cross_inside(A,B,C,D):
    return seg_x(A,C,B,D)

def fit_into_box(pts, box_min, box_max, margin=0.2):
    """점들을 지정한 박스 안에 스케일+이동"""
    P = np.array(pts, float)
    pmin = P[:,:2].min(axis=0)
    pmax = P[:,:2].max(axis=0)
    size = pmax - pmin
    box  = (box_max - box_min)[:2] - margin*2
    s = float(min(box[0]/max(size[0],EPS), box[1]/max(size[1],EPS)))
    o = box_min[:2] + margin
    out=[]
    for p in pts:
        q = np.array(p, float)
        q[:2] = (q[:2] - pmin) * s + o
        out.append(q)
    return out, s

# ===== 새로 추가된 좌표 생성기 =====

def compute_point_from_angle(A, AB_len, angleA_deg, AC_len):
    """
    점 A를 기준으로, AB 방향에서 angleA만큼 회전한 AC_len 거리 점을 계산.
    A: np.array([x,y,z])
    """
    theta = math.radians(angleA_deg)
    x = AC_len * math.cos(theta)
    y = AC_len * math.sin(theta)
    return (x, y)

def construct_polygon_points(order, lengths, angles):
    """
    주어진 꼭짓점 순서(order), 변 길이(lengths), 각(angles)로 점 좌표 생성.
    - 첫 점을 원점(0,0)에 두고
    - 두 번째 점을 x축 위에 위치
    - 이후 각 + 길이로 순차 계산
    """
    pts = {}
    if len(order) < 2:
        return pts

    # 첫 두 점
    pts[order[0]] = v3(0, 0)
    AB = lengths.get(f"{order[0]}{order[1]}", 1.0)
    pts[order[1]] = v3(AB, 0)

    current_angle = 0.0  # x축 기준
    for i in range(1, len(order)-1):
        a = order[i-1]; b = order[i]; c = order[i+1]
        seg_len = lengths.get(f"{b}{c}", None)
        ang = angles.get(b, None)
        if isinstance(ang, dict): ang = ang.get("deg", ang)
        if ang is None: ang = 180 - 180*(len(order)-2)/len(order)  # 임시 regular polygon 근사

        current_angle += math.radians(180 - ang)
        if seg_len is None: seg_len = 1.0
        dx = seg_len * math.cos(current_angle)
        dy = seg_len * math.sin(current_angle)
        pts[c] = v3(pts[b][0]+dx, pts[b][1]+dy)

    return pts
