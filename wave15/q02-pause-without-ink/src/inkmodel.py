"""Two-compartment quill model, ported from the parallel project
alxbouchard/voynich-research (research/2026-12-16-physique-de-la-plume,
ink.js + suite/rest.js), with no changes to its physics or constants.

State (x, y): x = tip fill fraction (tip capacity share p), y = upper
(reservoir) fill fraction.  Total charge fraction z = p*x + (1-p)*y.
During contact at speed v, deposit per mm is q0*x.  On lifting, k = 0 and
the two compartments exchange linearly at rate lambda.

All volumes in micro-litres, lengths in mm, times in seconds.
"""
import math

# --- constants from ink.js (Kim et al. 2011 contact law) -------------------
PHI, GAMMA, H, MU, R = 0.2, 0.063, 0.005, 0.0038, 0.05
A = PHI * GAMMA * (H / 1000) / MU * 1e6          # mm^2/s
AA = 0.16 * A                                   # speed-law numerator
BB = 5.55 * R                                   # speed-law offset, mm
VREF = 5.0


def wf(v):
    return AA / v + BB


def demand(v):
    """Nominal deposit, micro-litres per mm (Eq. 3 volume balance)."""
    return 2 * H * wf(v)


Q0 = demand(VREF)                               # uL/mm at 5 mm/s
D_MM = 60.0                                     # nominal charge in mm
C = Q0 * D_MM                                   # capacity, uL

# --- two-compartment parameters fixed by the other project ----------------
P_TIP = 1.0 / 3.0
LAMBDA = math.log(2) / 5.0                       # 1/s, halves the difference in 5 s
SPEED = 5.0
K = demand(SPEED) * SPEED / C                    # 1/s, equals 1/12


def total(state):
    return P_TIP * state[0] + (1 - P_TIP) * state[1]


def move(state, time, lam=LAMBDA, touch=True):
    """Exact 2x2 matrix exponential, same spectral-projector formula as rest.js."""
    x, y = state
    a = -(1 - P_TIP) * lam - (K if touch else 0.0) / P_TIP
    b = (1 - P_TIP) * lam
    c = P_TIP * lam
    d = -P_TIP * lam
    m = (a + d) / 2
    h = math.hypot((a - d) / 2, math.sqrt(b * c))
    if h == 0:
        return (x, y)
    up, lo = m + h, m - h
    g = (math.exp(up * time) - math.exp(lo * time)) / (2 * h)
    return (x * math.exp(lo * time) + g * ((a - lo) * x + b * y),
            y * math.exp(lo * time) + g * (c * x + (d - lo) * y))


def stroke_bins(state, length, bin_mm=5.0, speed=SPEED, lam=LAMBDA, touch=True):
    """Advance the pen over 'length' mm in 'bin_mm' bins.

    Returns (end_state, deposits) where deposits[i] is the liquid deposited in
    bin i, in nL per mm of line (q0 * tip fraction at the bin start would be
    the instantaneous rate; the bin value is the exact average over the bin).
    """
    n = int(round(length / bin_mm))
    ds = length / n
    deposits = []
    for _ in range(n):
        start = state
        state = move(state, ds / speed, lam, touch)
        deposits.append((total(start) - total(state)) * C / ds * 1000.0)  # nL/mm
    return state, deposits


def prep(length=25.0, speed=SPEED):
    """Write 'length' mm at constant speed from a full pen."""
    state = (1.0, 1.0)
    for _ in range(int(round(length * 10))):      # 0.1 mm steps for accuracy
        state = move(state, 0.1 / speed, LAMBDA, True)
    return state


def pause(state, seconds):
    return move(state, seconds, LAMBDA, False)


def dip_equilibrated(state, fill):
    """A dip that equilibrates both compartments to a common fill fraction."""
    return (fill, fill)


def dip_tip_only(state, added):
    """A dip that puts all added liquid into the tip first (secondary model)."""
    x, y = state
    x_new = min(1.0, x + added / P_TIP)
    return (x_new, y)


def profile(history, param, length=100.0, bin_mm=5.0):
    """Post-event deposit profile (nL/mm per bin) for one history.

    history 'pause': param = rest duration in seconds, no ink added.
    history 'dip':   param = common fill fraction after the dip.
    """
    pre = prep()
    if history == 'pause':
        state = pause(pre, param)
    elif history == 'dip':
        state = dip_equilibrated(pre, param)
    else:
        raise ValueError(history)
    _, dep = stroke_bins(state, length, bin_mm)
    return dep


def pre_profile(length=25.0, bin_mm=5.0):
    """The 25 mm of writing before the event (same under every hypothesis)."""
    state = (1.0, 1.0)
    _, dep = stroke_bins(state, length, bin_mm)
    return dep
