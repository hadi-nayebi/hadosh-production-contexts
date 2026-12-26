"""Shared helpers for the shot-plan checks (revision 3).

Conventions (shot-plan Appendix A): 36 x 20.25 mm sensor, 1920 x 1080 frame.
x east (m from the mid-city bridge), y north, z up. The camera faces west
(-x) unless a yaw (degrees, positive = toward south) is given.
Camera curves use the C2-continuous quintic ease S(u) = 10u^3 - 15u^4 + 6u^5,
whose peak rate is 1.875 x its average.
"""
import numpy as np

SW, SH = 36.0, 20.25
QPEAK = 1.875

def S(u):
    u = np.clip(u, 0.0, 1.0)
    return u**3 * (10 - 15*u + 6*u*u)

def dS(u):
    u = np.clip(u, 0.0, 1.0)
    return 30*u*u*(1-u)**2

def ease(t, t0, t1, a, b):
    """quintic ease of a value from a to b over [t0, t1]"""
    return a + (b-a)*S((t-t0)/(t1-t0))

def ease_rate(t, t0, t1, a, b):
    return (b-a)*dS((t-t0)/(t1-t0))/(t1-t0)

def log_ease(t, t0, t1, a, b):
    """quintic ease in log space (focal lengths, distances)"""
    return a*np.exp(np.log(b/a)*S((t-t0)/(t1-t0)))

def peak_log_rate(a, b, T):
    return abs(np.log(b/a))*QPEAK/T

def pct(r):
    """a log-rate per second as % per second"""
    return (np.exp(r)-1)*100

def herm5(p0, v0, a0, p1, v1, a1, T):
    """quintic Hermite on [0, T] matching position, velocity, acceleration"""
    A = np.array([[1, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0], [0, 0, 2, 0, 0, 0],
                  [1, T, T**2, T**3, T**4, T**5], [0, 1, 2*T, 3*T**2, 4*T**3, 5*T**4],
                  [0, 0, 2, 6*T, 12*T**2, 20*T**3]], float)
    c = np.linalg.solve(A, np.array([p0, v0, a0, p1, v1, a1], float))
    def f(t, d=0):
        t = np.asarray(t, float)
        if d == 0:
            return sum(c[i]*t**i for i in range(6))
        if d == 1:
            return sum(i*c[i]*t**(i-1) for i in range(1, 6))
        return sum(i*(i-1)*c[i]*t**(i-2) for i in range(2, 6))
    return f

def halfv(f): return np.degrees(np.arctan(10.125/f))
def halfh(f): return np.degrees(np.arctan(18.0/f))
def tsv(f): return np.degrees(np.arctan(0.9*10.125/f))
def tsh(f): return np.degrees(np.arctan(0.9*18.0/f))
def pxpm(d, f): return 1080*f/(SH*d)          # px per metre at distance d
def ypx(ang, f): return np.tan(np.radians(ang))*f/10.125*540   # px from centre, vertical
def xpx(ang, f): return np.tan(np.radians(ang))*f/18.0*960     # px from centre, horizontal

def cam_basis(pitch_deg, yaw_deg=0.0):
    """forward, right, up unit vectors for a camera facing west, yawed
    yaw_deg toward the south and pitched pitch_deg up."""
    p, y = np.radians(pitch_deg), np.radians(yaw_deg)
    fwd = np.array([-np.cos(p)*np.cos(y), -np.cos(p)*np.sin(y), np.sin(p)])
    right = np.array([-np.sin(y), np.cos(y), 0.0])   # north when yaw = 0
    up = np.cross(right, fwd)
    return fwd, right, up

def project(cam, pitch_deg, yaw_deg, f, P):
    """pixel offsets (x right, y up) from frame centre, and depth along the axis"""
    fwd, right, up = cam_basis(pitch_deg, yaw_deg)
    r = np.asarray(P, float) - np.asarray(cam, float)
    F = r @ fwd
    return (r @ right)/F*f/18.0*960, (r @ up)/F*f/10.125*540, F

def frame_rays(pitch_deg, yaw_deg, f, nv=31, nh=21):
    """unit ray directions over the full frame"""
    fwd, right, up = cam_basis(pitch_deg, yaw_deg)
    tv, th = 10.125/f, 18.0/f
    out = []
    for a in np.linspace(-1, 1, nv):
        for b in np.linspace(-1, 1, nh):
            d = fwd + a*tv*up + b*th*right
            out.append(d/np.linalg.norm(d))
    return out
