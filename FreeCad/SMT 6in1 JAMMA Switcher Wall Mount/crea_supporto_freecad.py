"""
Genera supporto_switcher.FCStd: modello FreeCAD nativo e parametrico del supporto per
SMT 6 in 1 JAMMA Switcher (rev 25.2). Ricostruzione di supporto_switcher.py (CadQuery).

Uso (da Terminale, nella cartella "supporto 3D"):
  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd crea_supporto_freecad.py
oppure in FreeCAD: Macro -> Macro... -> questo file -> Esegui.

Come e' fatto il file .FCStd
- Foglio "Parametri": tutte le quote con un alias (ALTEZZA, CORPO, NSX1, TL_X, ...).
- Foglio "Saldature": le saldature che cadono sotto una parte d'appoggio (X, Y, raggio pin).
- Ogni pezzo e' fatto di primitive Part (Box, Cylinder, Cone, Wedge) con quote ed espressioni
  legate ai fogli, unite e sottratte con booleane Part. Cambiando una cella e ricalcolando
  (Ctrl+R / F5) il modello si aggiorna.
- Cosa NON si aggiorna da solo, perche' e' una scelta logica fatta da questo script:
  quali saldature richiedono una tacca, quali nervature/torrette appartengono a ciascuna meta',
  da che parte della nervatura va ogni vite a parete. Se sposti molto nervature o fori,
  correggi i valori in PARAMETRI qui sotto e rilancia lo script (rigenera il file).

Riferimento: X = 0 pettine JAMMA, X = 297 bordo opposto (LUNGO_MISURATO); Y = 0 lato da 286, Y = 176.5 lato da 296;
Z = 0 parete, Z = ALTEZZA faccia d'appoggio del retro scheda.
"""
import os
import re
import numpy as np
import FreeCAD as App
import Part  # noqa: F401  (registra i tipi Part)

try:
    CARTELLA = os.path.dirname(os.path.abspath(__file__))
except NameError:
    CARTELLA = os.getcwd()
NOME_FILE = os.path.join(CARTELLA, 'supporto_switcher.FCStd')

# --------------------------------------------------------------------------------------------
# PARAMETRI (alias, valore, descrizione) -> diventano il foglio "Parametri"
# --------------------------------------------------------------------------------------------
PARAMETRI = [
    ('#', 'Scheda'),
    ('L_LUNGO', 296.0, 'lato lungo scheda (morsettiere), lungo X'),
    ('L_CORTO', 176.5, 'lato corto scheda, lungo Y'),
    ('SP', 1.5, 'spessore scheda'),
    ('INIZIO_286', 10.5, 'sul lato Y=0 (286 mm) il longherone parte da questa X'),
    ('INIZIO_296', 0.5, 'sul lato Y=176.5 il longherone parte da questa X'),
    ('#', 'Telaio'),
    ('ALTEZZA', 10.0, 'distanza parete - retro scheda'),
    ('NERV', 3.0, 'larghezza faccia d\'appoggio dei muretti'),
    ('CORPO', 7.0, 'larghezza longheroni sui lati lunghi'),
    ('FL_L', 12.0, 'flangia dei longheroni (larghezza oltre il corpo)'),
    ('FL_S', 2.5, 'spessore di tutte le flange'),
    ('FL_N', 22.0, 'flangia dei muretti (larghezza totale)'),
    ('TESTA_W', 7.0, 'larghezza nervatura di testa (X = L_LUNGO - TESTA_W .. L_LUNGO)'),
    ('BOSS_D', 8.0, 'diametro torrette viti scheda'),
    ('INS_D', 4.0, 'foro per inserto M3 a caldo'),
    ('INS_P', 6.0, 'profondita\' foro inserto'),
    ('VITE_LEGNO_D', 4.2, 'foro vite a legno per la parete'),
    ('SVASO_D', 8.5, 'diametro svasatura vite a parete'),
    ('VITE_DX', 6.25, 'distanza vite a parete dal centro del muretto'),
    ('VITE_DY', 14.0, 'distanza viti a parete dal corpo dei longheroni (sulle flange dei muretti)'),
    ('VITE_DY_LONG', 6.0, 'distanza viti a parete sulla flangia dei longheroni'),
    ('TACCA_P', 3.5, 'profondita\' tacche sotto le saldature'),
    ('TACCA_M', 1.2, 'margine attorno al pin nelle tacche'),
    ('#', 'Giunto a mezzo legno tra le due meta\''),
    ('GIUNTO_0', 136.0, 'inizio sovrapposizione'),
    ('GIUNTO_1', 146.0, 'fine sovrapposizione'),
    ('GIOCO', 0.2, 'gioco del giunto'),
    ('#', 'Muretti (X del centro)'),
    ('NSX1', 27.0, 'muretto sinistro slot 1'), ('NSX2', 73.6, 'slot 2'), ('NSX3', 118.0, 'slot 3'),
    ('NSX4', 163.5, 'slot 4'), ('NSX5', 208.5, 'slot 5'), ('NSX6', 253.8, 'slot 6'),
    ('NDX1', 42.25, 'muretto destro slot 1'), ('NDX2', 86.8, 'slot 2'), ('NDX3', 132.0, 'slot 3'),
    ('NDX4', 177.0, 'slot 4'), ('NDX5', 222.0, 'slot 5'), ('NDX6', 267.3, 'slot 6'),
    ('NTESTA', 293.5, 'centro nervatura di testa (serve per la sua flangia)'),
    ('#', 'Fori di montaggio scheda (dalla foto, DA VERIFICARE col calibro)'),
    ('TL_X', 14.35, ''), ('TL_Y', 4.05, ''), ('TMID_X', 147.75, ''), ('TMID_Y', 3.55, ''),
    ('TR_X', 292.55, ''), ('TR_Y', 3.65, ''), ('BL_X', 3.75, ''), ('BL_Y', 172.85, ''),
    ('BMID_X', 151.75, ''), ('BMID_Y', 173.15, ''), ('BR_X', 292.65, ''), ('BR_Y', 172.85, ''),
    ('C_X', 114.35, ''), ('C_Y', 76.85, ''),
    ('#', 'Guide laterali a binario'),
    ('GUIDA_T', 5.0, 'spessore corpo guida (contro il fianco del telaio)'),
    ('LABBRO', 1.5, 'quanto il bordino entra sopra la scheda'),
    ('LABBRO_SP', 1.5, 'spessore bordino'),
    ('GIOCO_SCHEDA', 0.6, 'gioco verticale: luce sotto il bordino = SP + GIOCO_SCHEDA'),
    ('GIOCO_LAT', 0.5, 'gioco laterale bordo scheda - guida'),
    ('INVITO', 3.0, 'lunghezza smusso d\'invito alle estremita\' del bordino'),
    ('FORO_LIBERO', 4.5, 'mezza larghezza del bordino tolto sopra un foro di montaggio'),
    ('VITE_D', 3.4, 'foro passante vite M3 (guide e fermi)'),
    ('TESTA_D', 6.2, 'lamatura testa vite M3'),
    ('TESTA_P', 2.0, 'profondita\' lamatura'),
    ('G286_1_X0', 12.0, 'guida lato 286 n.1'), ('G286_1_X1', 150.0, ''),
    ('G286_1_V1', 30.0, 'viti'), ('G286_1_V2', 80.0, ''), ('G286_1_V3', 130.0, ''),
    ('G286_2_X0', 150.0, 'guida lato 286 n.2'), ('G286_2_X1', 296.0, ''),
    ('G286_2_V1', 170.0, 'viti'), ('G286_2_V2', 230.0, ''), ('G286_2_V3', 280.0, ''),
    ('G296_1_X0', 62.0, 'guida lato 296 n.1 (solo tra le morsettiere)'), ('G296_1_X1', 145.0, ''),
    ('G296_1_V1', 88.0, 'viti'), ('G296_1_V2', 130.0, ''),
    ('G296_2_X0', 145.0, 'guida lato 296 n.2'), ('G296_2_X1', 228.0, ''),
    ('G296_2_V1', 165.0, 'viti'), ('G296_2_V2', 215.0, ''),
    ('#', 'Fermi di fine corsa (lato X = L_LUNGO)'),
    ('FERMO_L', 16.0, 'lunghezza'),
    ('FERMO_SOTTO', 0.3, 'il fermo resta sotto la faccia superiore della scheda di tanto'),
    ('FERMO_Y1', 45.0, 'posizione fermo 1'), ('FERMO_Y2', 130.0, 'posizione fermo 2'),
    ('#', 'Dime di verifica dei fori (la scheda ci si appoggia sopra col lato saldature in basso)'),
    ('FORO_SCHEDA_D', 3.4, 'diametro fori di montaggio della scheda'),
    ('PERNO_GIOCO', 0.5, 'perno = FORO_SCHEDA_D - PERNO_GIOCO (0.5 -> errore max 0.25 mm per foro)'),
    ('PERNO_H', 3.5, 'altezza perni sopra la torretta (smusso in punta compreso)'),
    ('DIMA_SP', 2.0, 'spessore barre della dima'),
    ('DIMA_BARRA', 6.0, 'larghezza barre della dima'),
    ('DIMA_BOSS_H', 5.0, 'altezza torrette della dima (le saldature sporgono ~2 mm)'),
    ('DIMA_BATTUTA', 3.0, 'spessore battute sui bordi X = 0 e X = L_LUNGO'),
    ('#', 'Parcheggio jumper: sulle guide lato 286, faccia verso lo sportello; 2 sedi per slot per spezzoni di header 2,54 da 2 pin'),
    ('JP_L', 5.3, 'sede della base plastica dello spezzone (2 pin = 5,08), lungo X'),
    ('JP_W', 2.7, 'sede, larghezza lungo Y (base 2,54)'),
    ('JP_PROF', 2.6, 'profondita\' sede (base plastica alta 2,5)'),
    ('JP_PIN_W', 1.2, 'fessura per i pin corti'),
    ('JP_PIN_P', 3.5, 'profondita\' della fessura sotto la sede (pin corti 3 mm)'),
    ('JP_PASSO', 8.0, 'interasse tra le 2 sedi di uno slot'),
    ('JP_NUM_P', 0.6, 'profondita\' del numero inciso'),
    ('JP_NUM_GAP', 1.5, 'distanza numero - sede'),
]
# Le X sopra (e quelle delle saldature in pins_f.npy) vengono dalla foto raddrizzata messa in scala
# su un lato lungo di 296 mm. Rimisurato col calibro il lato e' ~297: le X ricavate dalla foto
# si riscalano di LUNGO_MISURATO / LUNGO_FOTO. Il giunto, il gioco ecc. sono scelte di progetto e restano.
LUNGO_FOTO = 296.0
LUNGO_MISURATO = 297.0
SCALA_X = LUNGO_MISURATO / LUNGO_FOTO
DA_FOTO_X = set(['L_LUNGO', 'INIZIO_286', 'NTESTA'] + ['NSX%d' % i for i in range(1, 7)] +
                ['NDX%d' % i for i in range(1, 7)] +
                [f + '_X' for f in ('TL', 'TMID', 'TR', 'BL', 'BMID', 'BR', 'C')] +
                ['G286_%d_%s' % (n, k) for n in (1, 2) for k in ('X0', 'X1', 'V1', 'V2', 'V3')] +
                ['G296_%d_%s' % (n, k) for n in (1, 2) for k in ('X0', 'X1', 'V1', 'V2')])
PARAMETRI = [(r[0], round(r[1] * SCALA_X, 2), r[2]) if r[0] in DA_FOTO_X else r for r in PARAMETRI]
P = {r[0]: r[1] for r in PARAMETRI if r[0] != '#'}

FORI = ['TL', 'TMID', 'TR', 'BL', 'BMID', 'BR', 'C']
NSX = ['NSX%d' % i for i in range(1, 7)]
NDX = ['NDX%d' % i for i in range(1, 7)]
NERV_ALL = NSX + NDX + ['NTESTA']
GUIDE = {  # nome: (lato, x0, x1, viti)
    'guida_lato286_1': ('top', 'G286_1_X0', 'G286_1_X1', ['G286_1_V1', 'G286_1_V2', 'G286_1_V3']),
    'guida_lato286_2': ('top', 'G286_2_X0', 'G286_2_X1', ['G286_2_V1', 'G286_2_V2', 'G286_2_V3']),
    'guida_lato296_1': ('bot', 'G296_1_X0', 'G296_1_X1', ['G296_1_V1', 'G296_1_V2']),
    'guida_lato296_2': ('bot', 'G296_2_X0', 'G296_2_X1', ['G296_2_V1', 'G296_2_V2']),
}
FERMI = ['FERMO_Y1', 'FERMO_Y2']

# Parcheggio jumper: gruppi di 2 sedi + scritta incisa, sulla faccia delle guide verso lo sportello,
# il piu' vicino possibile ai jumper veri, lontano dalle viti della guida e dagli inviti.
# - slot 1..6 (ground lift 27/Gnd ed e/Gnd) sulle guide lato 286; lo slot 1 e' quello vicino al pettine
#   (verificato sulla scheda accesa);
# - "P/B" (jumper P1/B1 e P2/B2, scelta della combinazione di tasti; si tolgono se si usa solo il pulsante
#   Game Switch) sulla guida lato 296 n.1, vicina a dove stanno sulla scheda (X ~ 65-76 dalla foto).
# La scritta e' alta JP_NUM_H (fissa: e' testo, non segue il foglio) e va letta dallo sportello, pettine a destra.
JP_NUM_H = 3.5
JP_FONT = ('/System/Library/Fonts/Supplemental/', 'DIN Alternate Bold.ttf')
JP_PB_X = 70.0


def jp_testo_forma(testo):
    wires = Part.makeWireString(testo, JP_FONT[0], JP_FONT[1], JP_NUM_H, 0)
    facce = [Part.Face(w, 'Part::FaceMakerBullseye') for w in wires]
    return facce[0] if len(facce) == 1 else facce[0].fuse(facce[1:])


JP_GRUPPI = []   # (alias, testo, X del jumper vero, guida, viti della guida)
for _n in range(1, 7):
    _conn = (P['NSX%d' % _n] + P['NDX%d' % _n]) / 2
    _g = next(k for k in ('G286_1', 'G286_2') if P[k + '_X0'] <= _conn <= P[k + '_X1'])
    JP_GRUPPI.append(('PARK%d' % _n, str(_n), _conn, _g, ['%s_V%d' % (_g, i) for i in (1, 2, 3)]))
JP_GRUPPI.append(('PARK_PB', 'P/B', JP_PB_X, 'G296_1', ['G296_1_V1', 'G296_1_V2']))
JP_LARGH = {t: jp_testo_forma(t).BoundBox.XLength for _, t, _, _, _ in JP_GRUPPI}


def jp_ingombro(c, testo):
    """estensione in X del gruppo con centro c: sedi a c -/+ JP_PASSO/2, scritta dal lato +X"""
    return (c - P['JP_PASSO'] / 2 - P['JP_L'] / 2,
            c + P['JP_PASSO'] / 2 + P['JP_L'] / 2 + P['JP_NUM_GAP'] + JP_LARGH[testo])


def jp_posizioni():
    occupati, out = [], []
    for alias, testo, xj, g, viti in JP_GRUPPI:
        lim0, lim1 = P[g + '_X0'] + P['INVITO'] + 1.5, P[g + '_X1'] - P['INVITO'] - 1.5
        vx = [P[v] for v in viti]
        migliore = None
        for k in range(0, 400):
            for c in (xj + k * 0.25, xj - k * 0.25):
                a, b = jp_ingombro(c, testo)
                if a < lim0 or b > lim1:
                    continue
                if any(a < v + 6 and b > v - 6 for v in vx):
                    continue
                if any(gg == g and a < q1 + 1.5 and b > q0 - 1.5 for gg, q0, q1 in occupati):
                    continue
                migliore = c
                break
            if migliore is not None:
                break
        assert migliore is not None, 'nessun posto per il parcheggio jumper %s' % testo
        occupati.append((g,) + jp_ingombro(migliore, testo))
        out.append((alias, round(migliore, 2), 'centro delle 2 sedi jumper "%s" (jumper sulla scheda a X ~%.1f)' % (testo, xj)))
    return out


PARK = jp_posizioni()
PARAMETRI += PARK
P.update({a: v for a, v, _ in PARK})


def fx(f):
    return P[f + '_X'], P[f + '_Y']


# --------------------------------------------------------------------------------------------
# saldature: stessi filtri dello script CadQuery
# --------------------------------------------------------------------------------------------
pin = np.load(os.path.join(CARTELLA, 'pins_f.npy'))
pin[:, 0] *= SCALA_X
pin = pin[(pin[:, 1] > 8) & (pin[:, 1] < 175) & (pin[:, 2] >= 0.5)]
pin = np.array([p for p in pin if all((p[0] - fx(f)[0]) ** 2 + (p[1] - fx(f)[1]) ** 2 > 3.5 ** 2 for f in FORI)])


def nerv_ab(n):
    X = P[n]
    return (P['L_LUNGO'] - P['TESTA_W'], P['L_LUNGO']) if n == 'NTESTA' else (X - P['NERV'] / 2, X + P['NERV'] / 2)


SALDATURE = []   # (X, Y, raggio pin) solo per i pin sotto una parte che arriva alla faccia d'appoggio
for X, Y, d in pin:
    rp = max(d / 2, 0.9)
    r = rp + P['TACCA_M']
    sopra = Y - r < P['CORPO'] or Y + r > P['L_CORTO'] - P['CORPO']
    sopra |= any(X + r > nerv_ab(n)[0] and X - r < nerv_ab(n)[1] for n in NERV_ALL)
    sopra |= any((X - fx(f)[0]) ** 2 + (Y - fx(f)[1]) ** 2 < (P['BOSS_D'] / 2 + r) ** 2 for f in FORI)
    if sopra:
        SALDATURE.append((round(float(X), 3), round(float(Y), 3), round(float(rp), 3)))

# --------------------------------------------------------------------------------------------
# documento e fogli
# --------------------------------------------------------------------------------------------
if App.listDocuments().get('supporto_switcher'):
    App.closeDocument('supporto_switcher')
doc = App.newDocument('supporto_switcher')

sh = doc.addObject('Spreadsheet::Sheet', 'Parametri')
riga = 1
sh.set('A1', 'Parametro'); sh.set('B1', 'Valore (mm)'); sh.set('C1', 'Note')
sh.setStyle('A1:C1', 'bold')
for r in PARAMETRI:
    riga += 1
    if r[0] == '#':
        riga += 1 if riga > 2 else 0
        sh.set('A%d' % riga, r[1]); sh.setStyle('A%d' % riga, 'bold')
        continue
    alias, val, nota = r
    sh.set('A%d' % riga, alias)
    sh.set('B%d' % riga, repr(float(val)))
    sh.setAlias('B%d' % riga, alias)
    if nota:
        sh.set('C%d' % riga, "'" + nota)
sh.setColumnWidth('A', 130); sh.setColumnWidth('C', 520)

ss = doc.addObject('Spreadsheet::Sheet', 'Saldature')
ss.set('A1', 'X'); ss.set('B1', 'Y'); ss.set('C1', 'raggio pin')
ss.set('E1', "'Saldature sotto muretti/longheroni/torrette (da pins_f.npy, raggio minimo 0.9). "
              "Tacca = quadrato di lato 2*(raggio + TACCA_M), profondo TACCA_P.")
for i, (X, Y, rp) in enumerate(SALDATURE, start=2):
    ss.set('A%d' % i, repr(X)); ss.set('B%d' % i, repr(Y)); ss.set('C%d' % i, repr(rp))
doc.recompute()

ALIAS_RE = re.compile(r'\b(' + '|'.join(sorted(P, key=len, reverse=True)) + r')\b')


def E(s):
    """espressione con alias nudi -> riferimenti al foglio Parametri"""
    return ALIAS_RE.sub(lambda m: 'Parametri.' + m.group(1), str(s))


def gruppo(nome, padre=None):
    g = doc.addObject('App::DocumentObjectGroup', nome)
    if padre is not None:
        padre.addObject(g)
    return g


def _metti(o, g):
    if g is not None:
        g.addObject(o)
    return o


def box(nome, x0, x1, y0, y1, z0, z1, g=None):
    o = doc.addObject('Part::Box', nome)
    o.setExpression('Length', E('(%s) - (%s)' % (x1, x0)))
    o.setExpression('Width', E('(%s) - (%s)' % (y1, y0)))
    o.setExpression('Height', E('(%s) - (%s)' % (z1, z0)))
    o.setExpression('Placement.Base.x', E(x0))
    o.setExpression('Placement.Base.y', E(y0))
    o.setExpression('Placement.Base.z', E(z0))
    return _metti(o, g)


ROT = {'Z': App.Rotation(), '+Y': App.Rotation(App.Vector(1, 0, 0), -90),
       '-Y': App.Rotation(App.Vector(1, 0, 0), 90), '-X': App.Rotation(App.Vector(0, 1, 0), -90)}


def cil(nome, x, y, z, d, h, asse='Z', g=None):
    """cilindro di diametro d e lunghezza h, che parte da (x,y,z) lungo 'asse'"""
    o = doc.addObject('Part::Cylinder', nome)
    o.setExpression('Radius', E('(%s) / 2' % d))
    o.setExpression('Height', E(h))
    o.Placement.Rotation = ROT[asse]
    o.setExpression('Placement.Base.x', E(x))
    o.setExpression('Placement.Base.y', E(y))
    o.setExpression('Placement.Base.z', E(z))
    return _metti(o, g)


def multifuse(nome, forme, g=None, refine=False):
    o = doc.addObject('Part::MultiFuse', nome)
    o.Shapes = forme
    o.Refine = refine
    for f in forme:
        f.Visibility = False
    return _metti(o, g)


def taglio(nome, base, attrezzo, g=None, refine=True):
    o = doc.addObject('Part::Cut', nome)
    o.Base, o.Tool, o.Refine = base, attrezzo, refine
    base.Visibility = attrezzo.Visibility = False
    return _metti(o, g)


def comune(nome, a, b, g=None):
    o = doc.addObject('Part::Common', nome)
    o.Base, o.Tool = a, b
    a.Visibility = b.Visibility = False
    return _metti(o, g)


G_PEZZI = gruppo('Pezzi_da_stampare')
G_COS = gruppo('Costruzione')

# --------------------------------------------------------------------------------------------
# telaio: elementi a tutta lunghezza (la regione di ogni meta' li taglia)
# --------------------------------------------------------------------------------------------
G_TEL = gruppo('Telaio_elementi', G_COS)
EL = {}
EL['long_alto'] = box('Longherone_286', 'INIZIO_286', 'L_LUNGO', 0, 'CORPO', 0, 'ALTEZZA', G_TEL)
EL['long_alto_fl'] = box('Longherone_286_flangia', 'INIZIO_286', 'L_LUNGO', 0, 'CORPO + FL_L', 0, 'FL_S', G_TEL)
EL['long_basso'] = box('Longherone_296', 'INIZIO_296', 'L_LUNGO', 'L_CORTO - CORPO', 'L_CORTO', 0, 'ALTEZZA', G_TEL)
EL['long_basso_fl'] = box('Longherone_296_flangia', 'INIZIO_296', 'L_LUNGO',
                          'L_CORTO - CORPO - FL_L', 'L_CORTO', 0, 'FL_S', G_TEL)
for n in NERV_ALL:
    if n == 'NTESTA':
        EL[n] = box('Nervatura_testa', 'L_LUNGO - TESTA_W', 'L_LUNGO', 0, 'L_CORTO', 0, 'ALTEZZA', G_TEL)
    else:
        EL[n] = box('Muretto_' + n, '%s - NERV / 2' % n, '%s + NERV / 2' % n, 0, 'L_CORTO', 0, 'ALTEZZA', G_TEL)
    EL[n + '_fl'] = box('Flangia_' + n, '%s - FL_N / 2' % n, '%s + FL_N / 2' % n, 0, 'L_CORTO', 0, 'FL_S', G_TEL)
for f in FORI:
    EL['boss_' + f] = cil('Torretta_' + f, f + '_X', f + '_Y', 0, 'BOSS_D', 'ALTEZZA', 'Z', G_TEL)

# attrezzi di taglio condivisi
G_TAC = gruppo('Tacche_saldature', G_COS)
TACCHE = []   # (X, oggetto)
for i, (X, Y, rp) in enumerate(SALDATURE, start=2):
    r = '(Saldature.C%d + TACCA_M)' % i
    o = box('Tacca_%03d' % (i - 1), 'Saldature.A%d - %s' % (i, r), 'Saldature.A%d + %s' % (i, r),
            'Saldature.B%d - %s' % (i, r), 'Saldature.B%d + %s' % (i, r), 'ALTEZZA - TACCA_P', 'ALTEZZA + 1', G_TAC)
    TACCHE.append((X, o))

G_INS = gruppo('Fori_inserti_M3', G_COS)
INS = {}
for f in FORI:
    INS[f] = cil('Inserto_scheda_' + f, f + '_X', f + '_Y', 'ALTEZZA - INS_P', 'INS_D', 'INS_P + 1', 'Z', G_INS)
for nome, (lato, a, b, viti) in GUIDE.items():
    for v in viti:
        if lato == 'top':
            INS[v] = cil('Inserto_guida_' + v, v, 0, 'ALTEZZA / 2', 'INS_D', 'INS_P', '+Y', G_INS)
        else:
            INS[v] = cil('Inserto_guida_' + v, v, 'L_CORTO', 'ALTEZZA / 2', 'INS_D', 'INS_P', '-Y', G_INS)
for v in FERMI:
    INS[v] = cil('Inserto_fermo_' + v, 'L_LUNGO', v, 'ALTEZZA / 2', 'INS_D', 'INS_P', '-X', G_INS)


def viti_parete(lato, x0, x1, g):
    """stessa logica dello script CadQuery; restituisce le espressioni (x, y) dei punti"""
    GIUNTO_0, GIUNTO_1 = P['GIUNTO_0'], P['GIUNTO_1']
    punti = []
    for n in NERV_ALL:
        NX = P[n]
        if x0 + 8 < NX < x1 - 8 and n != 'NTESTA':
            segno = -1 if n in NSX else 1
            lim0 = x0 + 5 if x0 == 0 else GIUNTO_1 + 5
            lim1 = GIUNTO_0 - 5 if x0 == 0 else x1 - 5
            if not (lim0 < NX + segno * P['VITE_DX'] < lim1):
                segno = -segno
            xe = '%s %s VITE_DX' % (n, '-' if segno < 0 else '+')
            xv = NX + segno * P['VITE_DX']
            for ye, yv in (('CORPO + VITE_DY', P['CORPO'] + P['VITE_DY']), ('L_CORTO / 2', P['L_CORTO'] / 2),
                           ('L_CORTO - CORPO - VITE_DY', P['L_CORTO'] - P['CORPO'] - P['VITE_DY'])):
                punti.append((xe, ye, xv, yv))
    # sui longheroni: a meta' del tratto libero piu' lungo
    nv = sorted([(P[n], n) for n in NERV_ALL if x0 <= P[n] <= x1] +
                [(x0, 'GIUNTO_0' if x0 > 0 else '0'), (x1, 'GIUNTO_1' if x1 == GIUNTO_1 else 'L_LUNGO')])
    (va, ea), (vb, eb) = max(zip(nv[:-1], nv[1:]), key=lambda ab: ab[1][0] - ab[0][0])
    xm = '((%s) + (%s)) / 2' % (ea, eb)
    punti += [(xm, 'CORPO + VITE_DY_LONG', (va + vb) / 2, P['CORPO'] + P['VITE_DY_LONG']),
              (xm, 'L_CORTO - CORPO - VITE_DY_LONG', (va + vb) / 2,
               P['L_CORTO'] - P['CORPO'] - P['VITE_DY_LONG'])]
    oggetti = []
    for k, (xe, ye, X, Y) in enumerate(punti, start=1):
        vicino = min(abs(X - P[n]) for n in NERV_ALL)
        assert vicino > P['NERV'] / 2 + P['SVASO_D'] / 2 + 0.3, 'vite a parete sotto un muretto: %s,%s' % (X, Y)
        assert all((X - fx(f)[0]) ** 2 + (Y - fx(f)[1]) ** 2 > (P['BOSS_D'] / 2 + P['SVASO_D'] / 2) ** 2
                   for f in FORI)
        oggetti.append(cil('Vite_parete_%s_%02d' % (lato, k), xe, ye, -1, 'VITE_LEGNO_D', 'FL_S + 2', 'Z', g))
        c = doc.addObject('Part::Cone', 'Svaso_%s_%02d' % (lato, k))
        c.setExpression('Radius1', E('VITE_LEGNO_D / 2'))
        c.setExpression('Radius2', E('SVASO_D / 2'))
        c.setExpression('Height', E('(SVASO_D - VITE_LEGNO_D) / 2'))
        c.setExpression('Placement.Base.x', E(xe))
        c.setExpression('Placement.Base.y', E(ye))
        c.setExpression('Placement.Base.z', E('FL_S - (SVASO_D - VITE_LEGNO_D) / 2'))
        oggetti.append(_metti(c, g))
    print('  viti a parete %s:' % lato, [(round(p[2], 1), round(p[3], 1)) for p in punti])
    return oggetti


def meta(lato):
    GIUNTO_0, GIUNTO_1, L = P['GIUNTO_0'], P['GIUNTO_1'], P['L_LUNGO']
    x0, x1 = (0, GIUNTO_1) if lato == 'A' else (GIUNTO_0, L)
    g = gruppo('Costruzione_meta_' + lato, G_COS)
    elementi = [EL['long_alto'], EL['long_alto_fl'], EL['long_basso'], EL['long_basso_fl']]
    for n in NERV_ALL:
        if x0 - 3 < P[n] < x1 + 3:
            elementi += [EL[n], EL[n + '_fl']]
    elementi += [EL['boss_' + f] for f in FORI if x0 <= fx(f)[0] <= x1]
    unione = multifuse('Telaio_' + lato, elementi, g)
    if lato == 'A':
        regione = box('Regione_A', 0, 'GIUNTO_1', 0, 'L_CORTO', -1, 'ALTEZZA + 1', g)
        attrezzi = [box('Giunto_A_sopra', 'GIUNTO_0', 'GIUNTO_1 + 1', -1, 'L_CORTO + 1', 'ALTEZZA / 2', 'ALTEZZA + 1', g),
                    box('Giunto_A_centro', 'GIUNTO_0', 'GIUNTO_1 + 1', 'CORPO', 'L_CORTO - CORPO', -1, 'ALTEZZA + 1', g)]
    else:
        regione = box('Regione_B', 'GIUNTO_0', 'L_LUNGO', 0, 'L_CORTO', -1, 'ALTEZZA + 1', g)
        attrezzi = [box('Giunto_B_sotto', 'GIUNTO_0 - 1', 'GIUNTO_1 + GIOCO', -1, 'L_CORTO + 1', -1, 'ALTEZZA / 2 + GIOCO', g),
                    box('Giunto_B_centro', 'GIUNTO_0 - 1', 'GIUNTO_1 + GIOCO', 'CORPO', 'L_CORTO - CORPO', -1, 'ALTEZZA + 1', g),
                    box('Giunto_B_battuta', 'GIUNTO_0 - 1', 'GIUNTO_0 + GIOCO', -1, 'L_CORTO + 1', -1, 'ALTEZZA + 1', g)]
    sagoma = comune('Telaio_%s_nella_regione' % lato, unione, regione, g)
    attrezzi += [o for X, o in TACCHE if x0 - 3 <= X <= x1 + 3]
    attrezzi += [INS[f] for f in FORI if x0 <= fx(f)[0] <= x1]
    attrezzi += viti_parete(lato, x0, x1, g)
    for nome, (lt, a, b, viti) in GUIDE.items():
        attrezzi += [INS[v] for v in viti if x0 + 6 < P[v] < x1 - 6]
    if x1 >= L:
        attrezzi += [INS[v] for v in FERMI]
    tagli = multifuse('Tagli_' + lato, attrezzi, g)
    pezzo = taglio('supporto_meta_' + lato, sagoma, tagli, G_PEZZI)
    return pezzo


def numero_inciso(nome, testo, specchiata, g):
    """scritta incisa (forma fissa, posizionata con espressioni): ruotata di 180 gradi attorno a Z,
    cosi' si legge dallo sportello con il pettine a destra (X verso sinistra, Y verso il basso).
    Sulle guide lato 296 (costruite come quelle lato 286 e poi specchiate in Y) la si specchia prima."""
    forma = jp_testo_forma(testo)
    bb = forma.BoundBox
    forma.translate(App.Vector(-(bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, 0))
    forma.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 180)
    if specchiata:
        forma = forma.mirror(App.Vector(0, 0, 0), App.Vector(0, 1, 0))
    o = doc.addObject('Part::Feature', nome)
    o.Shape = forma.extrude(App.Vector(0, 0, P['JP_NUM_P'] + 1))
    return _metti(o, g)


def parcheggio_jumper(nome, lato, a, ztop, g):
    """sedi per spezzoni di header da 2 pin + scritta, sulla faccia della guida verso lo sportello"""
    attrezzi = []
    guida_key = a[:-3]   # 'G286_1_X0' -> 'G286_1'
    for k, testo, _, gk, _ in JP_GRUPPI:
        if gk != guida_key:
            continue
        sigla = k[4:].lower()
        for s, lab in ((-1, 'a'), (1, 'b')):
            cx = '%s %s JP_PASSO / 2' % (k, '-' if s < 0 else '+')
            attrezzi.append(box('%s_jp%s%s_sede' % (nome, sigla, lab), '%s - JP_L / 2' % cx, '%s + JP_L / 2' % cx,
                                '(-GUIDA_T - GIOCO_LAT) / 2 - JP_W / 2', '(-GUIDA_T - GIOCO_LAT) / 2 + JP_W / 2',
                                '%s - JP_PROF' % ztop, '%s + 1' % ztop, g))
            attrezzi.append(box('%s_jp%s%s_pin' % (nome, sigla, lab), '%s - 1.27 - JP_PIN_W / 2' % cx,
                                '%s + 1.27 + JP_PIN_W / 2' % cx,
                                '(-GUIDA_T - GIOCO_LAT) / 2 - JP_PIN_W / 2', '(-GUIDA_T - GIOCO_LAT) / 2 + JP_PIN_W / 2',
                                '%s - JP_PROF - JP_PIN_P' % ztop, '%s - JP_PROF + 0.01' % ztop, g))
        t = numero_inciso('%s_jp%s_scritta' % (nome, sigla), testo, lato == 'bot', g)
        t.setExpression('Placement.Base.x', E('%s + JP_PASSO / 2 + JP_L / 2 + JP_NUM_GAP + %s' % (k, JP_LARGH[testo] / 2)))
        t.setExpression('Placement.Base.y', E('(-GUIDA_T + LABBRO) / 2'))
        t.setExpression('Placement.Base.z', E('%s - JP_NUM_P' % ztop))
        attrezzi.append(t)
    return attrezzi


def guida(nome, lato, a, b, viti):
    g = gruppo('Costruzione_' + nome, G_COS)
    zl = 'ALTEZZA + SP + GIOCO_SCHEDA'
    corpo = box(nome + '_corpo', a, b, '-GUIDA_T', 0, 0, '%s + LABBRO_SP' % zl, g)
    labbro = box(nome + '_bordino', a, b, '-GUIDA_T', 'LABBRO', zl, '%s + LABBRO_SP' % zl, g)
    unione = multifuse(nome + '_unione', [corpo, labbro], g)
    attrezzi = [box(nome + '_luce_scheda', '%s - 1' % a, '%s + 1' % b, '-GIOCO_LAT', 'LABBRO + 1', 'ALTEZZA', zl, g)]
    for f in FORI:
        FX, FY = fx(f)
        if ((lato == 'top' and FY < 10) or (lato == 'bot' and FY > 160)) and P[a] - 5 < FX < P[b] + 5:
            attrezzi.append(box('%s_libero_%s' % (nome, f), '%s_X - FORO_LIBERO' % f, '%s_X + FORO_LIBERO' % f,
                                0, 'LABBRO + 1', '%s - 0.1' % zl, '%s + LABBRO_SP + 1' % zl, g))
    # inviti smussati: prisma triangolare (Wedge) con Y locale -> Z globale, Z locale -> -Y globale
    for xe, sgn in ((a, 1), (b, -1)):
        w = doc.addObject('Part::Wedge', '%s_invito_%s' % (nome, 'inizio' if sgn > 0 else 'fine'))
        w.Xmin, w.Ymin, w.X2min, w.X2max = 0, 0, 0, 0
        w.Xmax = 0
        if sgn > 0:
            w.Xmin = 0
            w.setExpression('Xmax', E('INVITO'))
        else:
            w.setExpression('Xmin', E('-INVITO'))
            w.Xmax = 0
        w.setExpression('Ymax', E('LABBRO_SP'))
        w.setExpression('Zmin', E('-(LABBRO + 0.01)'))
        w.Zmax = 0
        w.setExpression('Z2min', E('-(LABBRO + 0.01)'))
        w.Z2max = 0
        w.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90)
        w.setExpression('Placement.Base.x', E(xe))
        w.Placement.Base.y = 0
        w.setExpression('Placement.Base.z', E(zl))
        attrezzi.append(_metti(w, g))
    for v in viti:
        attrezzi.append(cil(nome + '_foro_' + v, v, 1, 'ALTEZZA / 2', 'VITE_D', 'GUIDA_T + 2', '-Y', g))
        attrezzi.append(cil(nome + '_lamatura_' + v, v, '-GUIDA_T + TESTA_P', 'ALTEZZA / 2', 'TESTA_D', 'TESTA_P', '-Y', g))
    attrezzi += parcheggio_jumper(nome, lato, a, zl + ' + LABBRO_SP', g)
    tagli = multifuse(nome + '_tagli', attrezzi, g)
    if lato == 'top':
        return taglio(nome, unione, tagli, G_PEZZI)
    t = taglio(nome + '_non_specchiata', unione, tagli, g)
    m = doc.addObject('Part::Mirroring', nome)
    m.Source = t
    m.Normal = App.Vector(0, 1, 0)
    m.setExpression('Base.y', E('L_CORTO / 2'))
    t.Visibility = False
    return _metti(m, G_PEZZI)


def fermo():
    g = gruppo('Costruzione_fermo', G_COS)
    corpo = box('fermo_corpo', '-FERMO_L / 2', 'FERMO_L / 2', '-GUIDA_T', 0, 0, 'ALTEZZA + SP - FERMO_SOTTO', g)
    t = multifuse('fermo_tagli', [cil('fermo_foro', 0, 1, 'ALTEZZA / 2', 'VITE_D', 'GUIDA_T + 2', '-Y', g),
                                  cil('fermo_lamatura', 0, '-GUIDA_T + TESTA_P', 'ALTEZZA / 2', 'TESTA_D', 'TESTA_P', '-Y', g)], g)
    return taglio('supporto_fermo_fine_corsa', corpo, t, G_PEZZI)


def barra(nome, p1, p2, g):
    """barra piatta larga DIMA_BARRA tra i punti p1 e p2 (coppie di espressioni x, y)"""
    (x1, y1), (x2, y2) = p1, p2
    dx, dy = '((%s) - (%s))' % (x2, x1), '((%s) - (%s))' % (y2, y1)
    ang = 'atan2(%s; %s)' % (dy, dx)
    o = doc.addObject('Part::Box', nome)
    o.setExpression('Length', E('sqrt(%s ^ 2 + %s ^ 2)' % (dx, dy)))
    o.setExpression('Width', E('DIMA_BARRA'))
    o.setExpression('Height', E('DIMA_SP'))
    o.Placement.Rotation = App.Rotation(App.Vector(0, 0, 1), 0)
    o.setExpression('Placement.Rotation.Angle', E(ang))
    o.setExpression('Placement.Base.x', E('(%s) + sin(%s) * DIMA_BARRA / 2' % (x1, ang)))
    o.setExpression('Placement.Base.y', E('(%s) - cos(%s) * DIMA_BARRA / 2' % (y1, ang)))
    return _metti(o, g)


def dima(nome, fori, barre, battuta):
    """Dima di verifica: torrette con perni nelle posizioni dei fori, collegate da barre piatte,
    piu' una battuta contro un bordo della scheda (con lo stesso gioco laterale delle guide)."""
    g = gruppo('Costruzione_' + nome, G_COS)
    parti = []
    for f in fori:
        parti.append(cil('%s_torretta_%s' % (nome, f), f + '_X', f + '_Y', 0, 'BOSS_D', 'DIMA_BOSS_H', 'Z', g))
        parti.append(cil('%s_perno_%s' % (nome, f), f + '_X', f + '_Y', 'DIMA_BOSS_H',
                         'FORO_SCHEDA_D - PERNO_GIOCO', 'PERNO_H - 0.8', 'Z', g))
        c = doc.addObject('Part::Cone', '%s_punta_%s' % (nome, f))
        c.setExpression('Radius1', E('(FORO_SCHEDA_D - PERNO_GIOCO) / 2'))
        c.setExpression('Radius2', E('(FORO_SCHEDA_D - PERNO_GIOCO) / 2 - 0.5'))
        c.Height = 0.8
        c.setExpression('Placement.Base.x', E(f + '_X'))
        c.setExpression('Placement.Base.y', E(f + '_Y'))
        c.setExpression('Placement.Base.z', E('DIMA_BOSS_H + PERNO_H - 0.8'))
        parti.append(_metti(c, g))
    for a, b in barre:
        pa = (a + '_X', a + '_Y') if isinstance(a, str) else a
        pb = (b + '_X', b + '_Y') if isinstance(b, str) else b
        parti.append(barra('%s_barra_%s_%s' % (nome, a if isinstance(a, str) else 'battuta',
                                               b if isinstance(b, str) else 'battuta'), pa, pb, g))
    x0, x1, y0, y1 = battuta
    parti.append(box(nome + '_battuta', x0, x1, y0, y1, 0, 'DIMA_BOSS_H + SP + 1', g))
    o = multifuse(nome, parti, refine=True)
    G_DIME.addObject(o)
    return o


print('Saldature con tacca:', len(SALDATURE))
A = meta('A')
B = meta('B')
guide = [guida(n, *v) for n, v in GUIDE.items()]
F = fermo()
F.Visibility = False   # il pezzo singolo (da stampare) sta all'origine; nel montaggio si vedono i link

# dime di verifica dei fori: TMID e BMID stanno su entrambe, cosi' si controlla anche la distanza tra le due
G_DIME = gruppo('Dime_verifica_fori')
DA = dima('dima_fori_A', ['TL', 'TMID', 'BL', 'BMID', 'C'],
          [('TL', 'TMID'), ('BL', 'BMID'), ('TL', 'BL'), ('TMID', 'BMID'), ('TL', 'C'), ('C', 'BMID'),
           ('BL', 'C'), ('C', 'TMID'), (('-GIOCO_LAT - 1', 110), ('TL_X', 110))],
          ('-GIOCO_LAT - DIMA_BATTUTA', '-GIOCO_LAT', 100, 120))
DB = dima('dima_fori_B', ['TMID', 'BMID', 'TR', 'BR'],
          [('TMID', 'TR'), ('BMID', 'BR'), ('TR', 'BR'), ('TMID', 'BMID'), ('TMID', 'BR'), ('BMID', 'TR'),
           (('TR_X - 4', 90), ('L_LUNGO + GIOCO_LAT + 1', 90))],
          ('L_LUNGO + GIOCO_LAT', 'L_LUNGO + GIOCO_LAT + DIMA_BATTUTA', 80, 100))
DA.Visibility = DB.Visibility = False

G_MON = gruppo('Montaggio')
for i, v in enumerate(FERMI, start=1):
    lk = doc.addObject('App::Link', 'fermo_fine_corsa_%d' % i)
    lk.LinkedObject = F
    lk.Placement.Rotation = App.Rotation(App.Vector(0, 0, 1), 90)
    lk.setExpression('Placement.Base.x', E('L_LUNGO'))
    lk.setExpression('Placement.Base.y', E(v))
    G_MON.addObject(lk)

s1 = box('sagoma_286', 'INIZIO_286 - 0.5', 'L_LUNGO', 0, 13, 'ALTEZZA', 'ALTEZZA + SP')
s2 = box('sagoma_296', 0, 'L_LUNGO', 13, 'L_CORTO', 'ALTEZZA', 'ALTEZZA + SP')
sag = doc.addObject('Part::MultiFuse', 'sagoma_scheda_riferimento')
sag.Shapes = [s1, s2]
sag.Refine = True
s1.Visibility = s2.Visibility = False
G_MON.addObject(sag)
G_COS.addObject(s1); G_COS.addObject(s2)

doc.recompute()

# controllo: nessun oggetto in errore, pezzi solidi validi ed entro 180 x 180
errori = [o.Name for o in doc.Objects if 'Invalid' in o.State or 'Error' in o.State]
assert not errori, 'oggetti in errore: %s' % errori
for o in [A, B] + guide + [F, DA, DB]:
    s = o.Shape
    bb = s.BoundBox
    assert s.isValid() and len(s.Solids) == 1, (o.Name, s.isValid(), len(s.Solids))
    assert min(bb.XLength, bb.YLength) <= 180 and max(bb.XLength, bb.YLength) <= 180 * 1.414, o.Name
    print('%-28s ingombro %6.1f x %6.1f x %5.1f mm  volume %6.1f cm3' % (
        o.Name, bb.XLength, bb.YLength, bb.ZLength, s.Volume / 1000))

# viste in GUI
if App.GuiUp:
    import FreeCADGui as Gui
    colori = {'supporto_meta_A': (0.90, 0.55, 0.25), 'supporto_meta_B': (0.35, 0.70, 0.35)}
    for o in [A, B] + guide:
        o.ViewObject.ShapeColor = colori.get(o.Name, (0.30, 0.45, 0.80))
    sag.ViewObject.ShapeColor = (0.10, 0.25, 0.60)
    sag.ViewObject.Transparency = 70
    G_COS.Visibility = False

doc.saveAs(NOME_FILE)
print('Salvato:', NOME_FILE)

# STL da stampare (cartella stl/), nella posizione del modello; il fermo e' all'origine
import Mesh
import MeshPart
os.makedirs(os.path.join(CARTELLA, 'stl'), exist_ok=True)
for o in [A, B] + guide + [F, DA, DB]:
    m = MeshPart.meshFromShape(Shape=o.Shape, LinearDeflection=0.02, AngularDeflection=0.1, Relative=False)
    Mesh.Mesh(m).write(os.path.join(CARTELLA, 'stl', o.Name + '.stl'))
print('STL esportati in', os.path.join(CARTELLA, 'stl'))
if App.GuiUp:
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView('ViewFit')
