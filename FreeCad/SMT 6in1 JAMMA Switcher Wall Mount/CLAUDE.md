# Supporto 3D per SMT 6 in 1 JAMMA Switcher (rev 25.2) - contesto per Claude Code

## Stato
Modello **FreeCAD nativo e parametrico**: `supporto_switcher.FCStd`, generato da `crea_supporto_freecad.py`
con FreeCADCmd (`"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" crea_supporto_freecad.py`).
Lo script rigenera anche gli STL in `stl/`.
- Foglio `Parametri`: tutte le quote con alias (`ALTEZZA` = H, `GIUNTO_0/1` = giunto, `NSX1..6`, `NDX1..6`, fori `TL_X`...).
  Nota: `H` e `G1` non sono alias validi in FreeCAD (unita' Henry / indirizzo di cella).
- Foglio `Saldature`: le 113 saldature che cadono sotto un appoggio (tacche).
- Primitive Part legate ai fogli con espressioni + booleane Part. Cambiando una cella e ricalcolando, il modello si aggiorna.
  Le scelte logiche (quali pin hanno la tacca, cosa appartiene a quale meta', lato delle viti a parete) le fa lo script:
  se si spostano molto muretti/fori si cambia PARAMETRI nello script e lo si rilancia.
- Verificato contro gli STEP CadQuery originali: guide e fermo identici (differenza booleana 0),
  meta' A/B identiche (0 punti discordi su 30.000 campionati, area uguale entro 0,01 mm2).
- Dime di verifica dei fori `dima_fori_A/B` (perni Ø2.9 su torrette da 5 mm, barre piatte, battuta sul bordo X=0 / X=297):
  da stampare prima del telaio; usano gli stessi alias dei fori del supporto.
- Riferimento storico: `riferimento/supporto_switcher_cadquery.py` (versione CadQuery da cui e' stato ricostruito).

## Requisiti dell'utente (Alex)
- Stampante: Bambu Lab A1 mini -> ogni pezzo entro 180 x 180 mm.
- Supporto avvitato a una parete verticale del cabinato (equivale al montaggio in piano).
- Installazione decisa (29/11/2026, foto in `imgs/cabinato_retro_*.jpg`): parete frontale interna del cabinato (di fronte allo sportello,
  sotto il telaio del monitor), lato componenti verso lo sportello. Visto dallo sportello: pettine JAMMA a DESTRA,
  fermi a sinistra, lato 286 in ALTO, morsettiere in BASSO. La Pandora (06/12/2026) e' in ALTO sulla parete sinistra, pettine verso l'alto, guida orizzontale: non disturba le schede.
  Destra/sinistra di Alex = guardando da dietro.
  Aggiornamento 03/12/2026: l'alimentatore non e' piu' sul fondo, e' avvitato alla parete DESTRA, un po' piu' in alto della Pandora.
  Il ripiano sopra l'alimentatore e' scartato. Schede: 2 CPS1 SF2 in plexi (320 x 247 x 69) + 2 Tekken 3 System 12 nel case stampato
  (misurato 265 x 220 x 49; il modello in printables/namco_system_12_* da' 266,4 x 224,5 x 49), in piedi sul fondo col pettine JAMMA in alto, testa a ~15 cm dalla parete frontale. Slot 1-2 SF2, 3 libero, 4-5 Tekken, 6 Pandora.
  Alex vuole un sistema MODULARE (cambiare/aggiungere schede cambiando solo i loro supporti) e niente che fletta avanti/indietro.
  Aggiornamento 06/12/2026: scartati i binari 2020 a terra (Alex temeva il gioco avanti/indietro con 2 viti in fila sul profilato).
  Soluzione scelta (proposta F), pezzi in FreeCad/Arcade Board Rack/ (vedi il suo README): due listelli di truciolare 19,5 x 70 lunghi 657,
  in piedi da fianco a fianco, appoggiati sul bordo del compensato laterale (17 mm, alto ~145) in moduli di selle stampati; uno subito
  davanti alla testa delle schede, uno dietro la coda (non attraversano le schede). Selle: moduli da 4 sedi (passo 24,1 continuo fra
  moduli, costola su un lato solo + modulo di chiusura), alti 70, avvitati dall'alto nel bordo del compensato; per lato: modulo col
  listello davanti + 2 centrali distanziali (toglibili; uno in piu' = listelli 96,4 piu' lontani) + modulo col listello dietro; listelli
  a 14 sedi. Sui listelli barre di attacchi a coda di rondine (6 e 4 sedi, passo 25, alte 70 a filo del listello); per listello 3 da 6 + 1 da 4.
  Ferma-scheda su misura con DUE lingue (CPS1 a +-25, S12 a +-12,5): CPS1 centrata su un attacco, S12 a meta' fra due; passo 100 / 87,5 / 75,
  6 schede = 511 mm. Ferma-scheda alti 175 (max A1 mini), da 44 a 219 mm dal fondo; la scheda appoggia sul fondo.
  CPS1: 68,5 fra le lastre, 77,5 coi piedini (a <1 cm dagli angoli, fuori dalla presa). S12: pettine sul lato lungo (confermato).
  Cabinato misurato: 665 parete-parete, 565 profondo. Tutto montato: assembly.py -> rack_assembly.FCStd (unico FCStd).
  Massimo: 7 schede con ferma-scheda standard (CPS1 su attacchi vicini), 8 (4+4, S12 a destra sotto l'alimentatore) solo con
  ferma-scheda custom per posto + barre 6+6+6+6: per ora non serve. Lo switcher collega comunque 5 schede + Pandora.
  Alternative scartate: A (binari 2020), B (zoccoli a incastro), C (listelli a parete), D (piastra), E (Dual Lock).
  Modello 3D: https://claude.ai/artifact/RKNv8LJSX7Ce8P7jHW3PnQ
- Montaggio: la scheda non scorre lungo le guide (le saldature urtano i muretti): si appoggia sulle guide in basso
  (lato morsettiere, montate prima con i fermi), si ruota contro la parete, si spinge sui fermi; poi guide in alto (lato 286).
- Attenzione all'orientamento: la terna del modello e' destrorsa (X, Y, Z verso i componenti). Vista dal lato componenti
  con X verso destra, Y va verso l'ALTO: pettine a sinistra => morsettiere in alto. Non disegnare piante con Y in basso
  senza specchiare (errore gia' fatto una volta).
- Le schede gioco si collegano con prolunghe JAMMA da 50 cm: sugli slot c'è solo la spinta di inserimento.
- Sostegno dietro a griglia (non pieno), niente sopra la scheda: deve restare accessibile per connettori e dip switch.
- **Due muretti per ogni connettore**, uno a sinistra e uno a destra.
- Le saldature sul retro sporgono circa 2 mm: dove un muretto passa sotto un pin serve una scanalatura di 3-4 mm
  (attuale: profonda 3,5 mm, larga pin + 1,2 mm per lato).
- **Guide laterali a binario sui lati lunghi**: la scheda si infila e si incastra. Scheda spessa 1,5 mm,
  "tenersi larghi" con i giochi (attuale: 2,1 mm sotto il bordino, 0,5 mm di lato).
- Ha inserti filettati M3 a caldo. Progetta in FreeCAD.

## Scheda (misure dell'utente + foto raddrizzata del retro)
- Lati lunghi 286 e 296 mm nominali (il "296" è quello delle morsettiere; ricontrollato col calibro è ~297: nello script `LUNGO_MISURATO` = 297 riscala di 297/296 tutte le X prese dalla foto, saldature comprese; nel foglio i valori sono già riscalati, quelli sotto sono le X originali da foto), lato corto 176,5 mm, spessore 1,5 mm.
- Riferimento: X = 0 bordo del pettine JAMMA, X = 297 bordo opposto; Y = 0 lato da 286, Y = 176,5 lato da 296;
  Z = 0 parete, Z = 10 faccia d'appoggio del retro scheda. Sul lato Y = 0 la scheda inizia a X ~ 10.
- 7 fori di montaggio da circa 3,4 mm (dalla foto, ±0,5 mm, DA VERIFICARE col calibro):
  TL (14.35, 4.05), Tmid (147.75, 3.55), TR (292.55, 3.65), BL (3.75, 172.85), Bmid (151.75, 173.15),
  BR (292.65, 172.85), centrale C (114.35, 76.85).
  Distanze attese (riscalate a 297): TL-TR 279,1; BL-BR 289,9; TR-BR 169,2 mm. Le X dei fori qui sopra sono quelle originali da foto.
- Connettori (doppia fila di pin): centri X ~ 35.5, 79.8, 125, 170, 215, 260.3; pin da Y ~ 14 a ~ 125.
- Muretti: a sinistra X = 27.0, 73.6, 118.0, 163.5, 208.5, 253.8; a destra X = 42.25, 86.8, 132.0, 177.0, 222.0, 267.3;
  nervatura di testa X = 289..296.
- Posizioni delle saldature: `pins_f.npy` (X, Y, diametro in mm). Nello script vengono scartati i falsi positivi:
  Y < 8, Y > 175, diametro < 0,5, e quelli entro 3,5 mm dai fori.
- Morsettiere che sporgono dal bordo Y = 176,5 alle X ~ 10-38, 40-55, 236-259, 265-292: le guide lì non ci sono
  (attuali: X 62-145 e 145-228).
- Lato X = 0 (pettine JAMMA) libero per il connettore del cablaggio.

## Pezzi
supporto_meta_A (X 0-146) e supporto_meta_B (X 136-297), uniti a mezzo legno sui longheroni; 4 guide;
2 fermi di fine corsa sul lato X = 297 (nel .FCStd sono App::Link del pezzo singolo).
Parcheggio jumper (01/12/2026): sulle 2 guide lato 286, faccia verso lo sportello, 2 sedi per slot per spezzoni di header
2,54 da 2 pin (jumper ground lift 27/Gnd ed e/Gnd) + numero inciso (font DIN Alternate Bold, ruotato 180 gradi per
leggerlo dallo sportello col pettine a destra). Posizioni calcolate dallo script (`PARK1..6`), lontano da viti e inviti.
Slot 1 = vicino al pettine (verificato da Alex il 01/12/2026). Piu' un gruppo "P/B" (2 sedi, `PARK_PB`) sulla guida
lato 296 n.1 per i jumper P1/B1 e P2/B2, che si tolgono se si usa solo il pulsante Game Switch. Totale 14 sedi.
Viti a legno per la parete sulle flange (mai sotto un muretto).
File utili in `riferimento/`: `verifica_appoggi_sul_retro.jpg` (zone di appoggio sopra la foto del retro), `sezione_guida.png`,
`pianta_viti_parete.png`.

## Tasto Game Switch (01/12/2026)
Modello a parte `tasto_game_switch.FCStd` da `crea_tasto_freecad.py` (foglio `Parametri`, stesso stile), foto in
`riferimento/tasto_game_switch/`. Switch tattile (corpo 11,4 mm = 0,449 in) sulla faccia di SOPRA di un pannello di legno da
18 mm, premuto da SOTTO attraverso un foro da 8 mm coperto sotto da una rete metallica nera (fori ~1,5, sfalsati, passo ~3,0
ricavato dalla foto: Alex aveva misurato "5,1 mm agli estremi di 2 fori").
Alex vuole cose semplici: niente staffa a scatola (deve saldare i fili prima), niente flangia sotto il legno.
La rete e' gia' fissata e i suoi fori non sono centrati sul foro (foto 01/12/2026: il piu' vicino a ~0,8 mm dal centro),
quindi niente triangolo di 3 perni. Versione attuale (su idea di Alex):
`prolunga_tasto` appoggia sulla rete, gambo Ø6 (si sposta ±1 nel foro da 8), esce dal legno con un'impugnatura zigrinata
Ø10 (da Z 1 a 6,8) per girarla/spostarla; UN perno Ø1.2 fuori asse di 0,9 (raggiunge fori fino a 2,05 mm dal centro;
in rete sfalsata passo 3 serve 1,73) sporge 1,5 mm; in cima incavo tondo per il quadratino giallo + perno Ø1.2 nel mini foro.
Lo switch capovolto appoggia per gravita' sulla prolunga; `linguetta_tasto` = ponticello alto 12,3 avvitato al legno,
0,4 mm sopra il dorso dello switch (premendo sale di 0,4, batte e scatta) + `LG_RIALZO` 3,2 mm: correzione empirica
(01/12/2026, legno 18 mm: la linguetta stampata funzionava solo con 2 rondelle sotto ogni piede, 3,2 mm in tutto; causa
non chiarita, forse rete non a filo o attuatore piu' alto). Scivoli tra gambe e piedi (Part::Wedge), fino a 0,5 dalla svasatura.
Con le rondelle restava un po' di gioco prima del clic: Alex ha provato un tappino 4x4 sul quadratino giallo e andava bene
quello da 0,8 mm (02/12/2026). Il tappino ora e' dentro la prolunga: `GRIP_H` 5,0 -> 5,8, e `LG_RIALZO` 3,2 -> 2,4 cosi' la
linguetta resta identica (ponte a Z 13,5). Rimesso il perno di centraggio Ø1.2 x 0,6 nel mini foro.
DA VERIFICARE: `ATT_SP` (1,85 da foto), `RETE_SP`, `RETE_PASSO`. STL del tasto gia' orientati per la stampa.
Modellino 3D: https://claude.ai/artifact/XjgEgpQdnprQFgU2GfDDeS

## Fermacavi (02/12/2026)
`fermacavi.FCStd` da `crea_fermacavi_freecad.py` (stesso stile, foglio `Parametri`): clip apribile avvitata al legno per ~10 cavetti
da 1-1,3 mm in fila. Alex: "tipo a U, aperta da un lato", poi "va bene anche una clip che posso aprire e chiudere".
Spalla con 2 orecchie ai lati (lungo Y, i cavi), una vite svasata per orecchia, dietro il canale (X <= FC_PAR):
Alex aveva chiesto le viti di lato perche' col piede lungo era troppo lunga (41 -> 26,5 mm). Base sotto i cavi, braccio elastico (1,4 mm)
con labbro a 0,3 mm dalla base (facce dritte, resta chiusa da sola) e linguetta per l'unghia (smusso 45 gradi sotto):
si solleva ~1,8 mm (deformazione 1,2%), si infilano i cavi di lato. Si stampa in piano come montata (braccio a ponte):
di fianco non si puo' piu' per via delle orecchie. Scartato lo scatto con montante a gancio: troppo corto, si spezzerebbe in PLA.

## Cartelle
Questo modello: repo git ~/gitarea/talex/3d-print-lab, cartella `FreeCad/SMT 6in1 JAMMA Switcher Wall Mount/`.
Documentazione della scheda (descrizione, foto complete, close up, componenti):
~/Downloads/talex/SMT Repair 2025 rev 25.2 - 6 in 1 JAMMA Switcher/ (copia su NAS:
/Volumes/home/Games/retrogaming/My Consoles - Arcade Systems/SMT Repair 2025 rev 25.2 - 6 in 1 JAMMA Switcher/,
lento, sincronizzare con rsync -rt).
