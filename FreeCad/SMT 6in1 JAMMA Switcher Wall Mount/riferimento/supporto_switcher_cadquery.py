"""
Supporto stampabile in 3D per SMT 6 in 1 JAMMA Switcher (rev 25.2)
Generato con CadQuery (stesso motore OpenCascade di FreeCAD).

Sistema di riferimento (mm), scheda vista dal LATO COMPONENTI attraverso il supporto:
  X = lungo la scheda, 0 = bordo del pettine JAMMA, 296 = bordo opposto
  Y = lungo il lato corto, 0 = lato lungo da 286 mm, 176.5 = lato lungo da 296 mm (morsettiere)
  Z = 0 parete del cabinato, Z = H faccia su cui appoggia il retro della scheda

Pezzi (tutti entro 180x180 per Bambu Lab A1 mini):
  meta_A  : X 0..146   (lato pettine JAMMA)
  meta_B  : X 136..296 (si incastra a mezzo legno con meta_A)
  clip    : guida laterale per il bordo scheda (stampane 10), avvitata nei fianchi con M3 + inserto
"""
import numpy as np
import cadquery as cq

# ------------------------- parametri -------------------------
L_LUNGO, L_CORTO, L_286 = 296.0, 176.5, 286.0
H = 10.0            # distanza scheda-parete (i pin sporgono ~2.5 mm, il connettore JAMMA ~6)
SP = 1.5            # spessore scheda
NERV = 3.0          # larghezza faccia d'appoggio delle nervature
CORPO = 7.0         # spessore dei longheroni sui lati lunghi
FL_L, FL_S = 12.0, 2.5   # flangia alla base dei longheroni (larghezza, spessore)
FL_N = 22.0              # flangia alla base delle nervature (larghezza totale)
BOSS_D = 8.0
INS_D, INS_P = 4.0, 6.0  # foro per inserto M3 a caldo (diametro, profondita')
VITE_LEGNO_D, SVASO_D = 4.2, 8.5
TACCA_P, TACCA_M = 3.5, 1.2   # profondita' tacche sui pin, margine attorno al pin
GIUNTO = (136.0, 146.0)       # zona di sovrapposizione mezzo legno
GIOCO = 0.2

FORI = {  # fori di montaggio della scheda (misurati dalla foto raddrizzata)
    'TL': (14.35, 4.05), 'Tmid': (147.75, 3.55), 'TR': (292.55, 3.65),
    'BL': (3.75, 172.85), 'Bmid': (151.75, 173.15), 'BR': (292.65, 172.85),
    'C': (114.35, 76.85)}
NERV_SX = [27.0, 73.6, 118.0, 163.5, 208.5, 253.8]   # a sinistra di ogni slot (lato pettine)
NERV_DX = [42.25, 86.8, 132.0, 177.0, 222.0, 267.3]  # a destra di ogni slot (corsia tra connettore e relè)
NERVATURE_X = sorted(NERV_SX + NERV_DX) + [293.5]   # + bordo opposto al pettine
# guide laterali a binario (pezzi separati, avvitati sui fianchi dei longheroni)
GUIDE_TOP = [(12.0, 150.0, [30.0, 80.0, 130.0]), (150.0, 296.0, [170.0, 230.0, 280.0])]   # lato Y=0 (286)
GUIDE_BOT = [(62.0, 145.0, [88.0, 130.0]), (145.0, 228.0, [165.0, 215.0])]                # lato Y=176.5 (296): solo tra le morsettiere
LABBRO, LABBRO_SP, GIOCO_SCHEDA, GUIDA_T = 1.5, 1.5, 0.6, 5.0
GIOCO_LAT = 0.5
CLIP_TOP = [x for a, b, xs in GUIDE_TOP for x in xs]
CLIP_BOT = [x for a, b, xs in GUIDE_BOT for x in xs]
CLIP_END = [45.0, 130.0]                    # fermi di battuta lungo X=296

pin = np.load('pins_f.npy')   # X, Y, diametro dei pin saldati (dal retro)
# sul bordo alto (Y<8) e sul filo del bordo basso non ci sono saldature (verificato in foto: riflessi e residui);
# i puntini < 0.5 mm sono via o riflessi. I fori di montaggio, chiari in foto, non sono pin.
pin = pin[(pin[:, 1] > 8) & (pin[:, 1] < 175) & (pin[:, 2] >= 0.5)]
pin = np.array([p for p in pin if all((p[0]-fx)**2 + (p[1]-fy)**2 > 3.5**2 for fx, fy in FORI.values())])


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cil(x, y, d, z0, z1):
    return cq.Workplane('XY').circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def struttura(x0, x1):
    """Telaio completo tra x0 e x1 (prima del taglio a mezzo legno)."""
    s = None
    def add(o):
        nonlocal s
        s = o if s is None else s.union(o)
    # longherone alto (Y=0): la scheda li' inizia a X=10 (lato da 286)
    add(box(max(x0, 10.5), x1, 0, CORPO, 0, H))
    add(box(max(x0, 10.5), x1, 0, CORPO + FL_L, 0, FL_S))
    # longherone basso (Y=176.5): parte da X=0.5
    add(box(max(x0, 0.5), x1, L_CORTO - CORPO, L_CORTO, 0, H))
    add(box(max(x0, 0.5), x1, L_CORTO - CORPO - FL_L, L_CORTO, 0, FL_S))
    # nervature trasversali
    for X in NERVATURE_X:
        if x0 - 3 < X < x1 + 3:
            a, b = max(x0, X - NERV / 2), min(x1, X + NERV / 2)
            if X > 290:   # nervatura di testa: piu' spessa, ci si avvitano le clip
                a, b = max(x0, L_LUNGO - 7.0), L_LUNGO
            add(box(a, b, 0, L_CORTO, 0, H))
            add(box(max(x0, X - FL_N / 2), min(x1, X + FL_N / 2), 0, L_CORTO, 0, FL_S))
    # torrette per le viti della scheda
    for (X, Y) in FORI.values():
        if x0 <= X <= x1:
            add(cil(X, Y, BOSS_D, 0, H))
    return s


def tacche(s, x0, x1):
    """Abbassa la faccia d'appoggio dove passerebbe sopra un pin saldato."""
    sol = s
    for X, Y, d in pin:
        if not (x0 - 3 <= X <= x1 + 3):
            continue
        r = max(d / 2, 0.9) + TACCA_M
        # solo se il pin e' sopra una parte che arriva in cima
        sopra = False
        if Y - r < CORPO or Y + r > L_CORTO - CORPO:
            sopra = True
        for NX in NERVATURE_X:
            a, b = (NX - NERV / 2, NX + NERV / 2) if NX < 290 else (L_LUNGO - 7.0, L_LUNGO)
            if X + r > a and X - r < b:
                sopra = True
        for (FX, FY) in FORI.values():
            if (X - FX) ** 2 + (Y - FY) ** 2 < (BOSS_D / 2 + r) ** 2:
                sopra = True
        if sopra:
            sol = sol.cut(box(X - r, X + r, Y - r, Y + r, H - TACCA_P, H + 1))
    return sol


def fori(s, x0, x1):
    for (X, Y) in FORI.values():
        if x0 <= X <= x1:
            s = s.cut(cil(X, Y, INS_D, H - INS_P, H + 1))
    # viti a legno per la parete: sulla flangia di ogni nervatura, dal lato lontano dal connettore
    punti = []
    for NX in NERVATURE_X:
        if x0 + 8 < NX < x1 - 8 and NX < 290:
            dx = -6.25 if NX in NERV_SX else 6.25
            lim0 = x0 + 5 if x0 == 0 else GIUNTO[1] + 5     # fuori dalla zona del giunto
            lim1 = GIUNTO[0] - 5 if x0 == 0 else x1 - 5
            if not (lim0 < NX + dx < lim1):
                dx = -dx
            for Y in (CORPO + 14, L_CORTO / 2, L_CORTO - CORPO - 14):
                punti.append((NX + dx, Y))
    # sui longheroni: a meta' tra due nervature, lontano da tutto
    nv = [n for n in NERVATURE_X if x0 <= n <= x1] + [x0, x1]
    nv.sort()
    gap = max(zip(nv[:-1], nv[1:]), key=lambda ab: ab[1] - ab[0])
    xm = (gap[0] + gap[1]) / 2
    punti += [(xm, CORPO + 6), (xm, L_CORTO - CORPO - 6)]
    for (X, Y) in punti:
        vicino = min(abs(X - n) for n in NERVATURE_X)
        assert vicino > NERV / 2 + SVASO_D / 2 + 0.3, f'foro vite a parete sotto una nervatura: {X},{Y}'
        assert all((X - fx) ** 2 + (Y - fy) ** 2 > (BOSS_D / 2 + SVASO_D / 2) ** 2 for fx, fy in FORI.values())
        s = s.cut(cil(X, Y, VITE_LEGNO_D, -1, FL_S + 1))
        s = s.cut(cq.Workplane('XY').circle(SVASO_D / 2).workplane(offset=-(SVASO_D - VITE_LEGNO_D) / 2)
                  .circle(VITE_LEGNO_D / 2).loft().translate((X, Y, FL_S)))
    print('  viti a parete:', [(round(x, 1), round(y, 1)) for x, y in punti])
    # inserti orizzontali per le clip
    for X in CLIP_TOP:
        if x0 + 6 < X < x1 - 6:
            s = s.cut(cq.Workplane('XZ').circle(INS_D / 2).extrude(-INS_P).translate((X, 0, H / 2)))
    for X in CLIP_BOT:
        if x0 + 6 < X < x1 - 6:
            s = s.cut(cq.Workplane('XZ').circle(INS_D / 2).extrude(INS_P).translate((X, L_CORTO, H / 2)))
    if x1 >= L_LUNGO:
        for Y in CLIP_END:
            s = s.cut(cq.Workplane('YZ').circle(INS_D / 2).extrude(-INS_P).translate((L_LUNGO, Y, H / 2)))
    return s


def meta(lato):
    g0, g1 = GIUNTO
    if lato == 'A':
        s = struttura(0, g1)
        # oltre g0 resta solo la meta' bassa dei longheroni
        s = s.cut(box(g0, g1 + 1, -1, L_CORTO + 1, H / 2, H + 1))
        s = s.cut(box(g0, g1 + 1, CORPO, L_CORTO - CORPO, -1, H + 1))
        x0, x1 = 0, g1
    else:
        s = struttura(g0, L_LUNGO)
        s = s.cut(box(g0 - 1, g1 + GIOCO, -1, L_CORTO + 1, -1, H / 2 + GIOCO))
        s = s.cut(box(g0 - 1, g1 + GIOCO, CORPO, L_CORTO - CORPO, -1, H + 1))
        s = s.cut(box(g0 - 1, g0 + GIOCO, -1, L_CORTO + 1, -1, H + 1))
        x0, x1 = g0, L_LUNGO
    s = s.intersect(box(0, L_LUNGO, 0, L_CORTO, -1, H + 1))   # niente fuori dalla sagoma scheda
    s = tacche(s, x0, x1)
    s = fori(s, x0, x1)
    return s


def clip():
    """Guida laterale: si avvita sul fianco del telaio, sporge 1.3 mm sopra la faccia d'appoggio
    (non supera la superficie superiore della scheda)."""
    LX, T, Z = 16.0, 5.0, H + SP - 0.3
    c = box(-LX / 2, LX / 2, -T, 0, 0, Z)
    c = c.cut(cq.Workplane('XZ').circle(1.7).extrude(T + 2).translate((0, 1, H / 2)))
    c = c.cut(cq.Workplane('XZ').circle(3.1).extrude(2.0).translate((0, -T + 2.0, H / 2)))
    return c


def guida(x0, x1, viti, lato):
    """Binario a L rovesciata: corpo contro il fianco del telaio + labbro di 1.5 mm sopra il bordo scheda.
    Costruita per il lato Y=0; per l'altro lato viene specchiata."""
    zl = H + SP + GIOCO_SCHEDA
    g = box(x0, x1, -GUIDA_T, 0, 0, zl + LABBRO_SP)            # corpo
    g = g.union(box(x0, x1, -GUIDA_T, LABBRO, zl, zl + LABBRO_SP))   # labbro
    g = g.cut(box(x0 - 1, x1 + 1, -GIOCO_LAT, LABBRO + 1, H, zl))   # gioco laterale e verticale per la scheda
    # niente labbro sopra i fori di montaggio
    for (FX, FY) in FORI.values():
        if (lato == 'top' and FY < 10) or (lato == 'bot' and FY > 160):
            if x0 - 5 < FX < x1 + 5:
                g = g.cut(box(FX - 4.5, FX + 4.5, 0, LABBRO + 1, zl - 0.1, zl + LABBRO_SP + 1))
    # invito smussato alle estremita' del labbro
    for xe, sgn in ((x0, 1), (x1, -1)):
        w = cq.Workplane('XZ').polyline([(xe, zl), (xe + sgn * 3, zl), (xe, zl + LABBRO_SP)]).close().extrude(-(LABBRO + 0.01))
        g = g.cut(w)
    for X in viti:
        g = g.cut(cq.Workplane('XZ').circle(1.7).extrude(GUIDA_T + 2).translate((X, 1, H / 2)))
        g = g.cut(cq.Workplane('XZ').circle(3.1).extrude(2.0).translate((X, -GUIDA_T + 2.0, H / 2)))
    if lato == 'bot':
        g = g.mirror('XZ').translate((0, L_CORTO, 0))
    return g


if __name__ == '__main__':
    import os
    os.makedirs('out', exist_ok=True)
    A, B, C = meta('A'), meta('B'), clip()
    parti = [('supporto_meta_A', A), ('supporto_meta_B', B), ('supporto_fermo_fine_corsa', C)]
    for i, (a, b, v) in enumerate(GUIDE_TOP):
        parti.append((f'guida_lato286_{i+1}', guida(a, b, v, 'top')))
    for i, (a, b, v) in enumerate(GUIDE_BOT):
        parti.append((f'guida_lato296_{i+1}', guida(a, b, v, 'bot')))
    for nome, o in parti:
        cq.exporters.export(o, f'out/{nome}.step')
        cq.exporters.export(o, f'out/{nome}.stl', tolerance=0.05, angularTolerance=0.1)
        bb = o.val().BoundingBox()
        print(nome, 'ingombro', round(bb.xlen, 1), 'x', round(bb.ylen, 1), 'x', round(bb.zlen, 1), 'mm',
              'volume', round(o.val().Volume() / 1000, 1), 'cm3')
    ass = A.union(B)
    for nome, o in parti[2:]:
        if nome.startswith('guida'):
            ass = ass.union(o)
    cq.exporters.export(ass, 'out/assemblato_anteprima.step')
