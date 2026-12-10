# XILONAI: factorul comun din comparațiile cronologice

Punctul de plecare este `7d0dcc12e1c2ace5ffe79a78991591fd2af7e1db`
și lista exactă a celor 55 de grafuri active. Auditul istoric și inventarul
omis sunt registre separate. Fiecare arbore de bază este verificat înainte
de reutilizare. Extensiile acoperă numai cutiile frunzelor rămase deschise.

## Factorizarea comparației

Dacă fiecare drum către (U_i) și (U_{i+1}) trece printr-un nod
(U_d>0), fiecare subexpresie se poate scrie
(U_v=U_dQ_v) pentru (v=i,i+1). Construim exact polinoamele
(Q_v) oprind recurența la (Q_d=1). Astfel,
[
 U_{i+1}-U_i=U_d(Q_{i+1}-Q_i).
]
Semnul nu depinde de factorul comun pozitiv. Anulăm apoi monomii
identici în diferență. Frunza `chron-core` se acceptă când limita
superioară exactă a diferenței reduse este cel mult zero,
adică (Q_{i+1}-Q_i\le0), incompatibil cu creșterea strictă.

Frunza alternativă `chron-match` potrivește fiecare termen pozitiv
cu o apariție distinctă a unui termen negativ cel puțin la fel de mare.
La compararea a două monomii anulăm coordonatele comune. În exponentul
rămas, orice pereche (g_x-g_y) poate fi limitată inferior cu opusul
limitei superioare certificate pentru (g_y-g_x). Coordonatele
nepereche folosesc limitele intervalelor; o limită necesară absentă
împiedică acea potrivire. O potrivire completă acoperă toți termenii
pozitivi și dovedește diferența nepozitivă. În submodulul
`chron-affine`, substituim și variabilele fixate de cutie, respectiv
diferențele exacte deja certificate de rândurile domeniului. Grupăm
coeficienții **cu semn** înainte de a calcula limita superioară,
astfel încât termenii identici se pot anula chiar când poziția
lor comună nu este fixată. Verificatorul Python
reconstruiește independent atât dominatorul, cât și potrivirea.

Referințe de metodă, nu premise despre conjectură:
[Lengauer–Tarjan, dominatori în grafuri](https://doi.org/10.1145/357062.357071)
și [Thurber–Clift, lanțuri de adunare](https://doi.org/10.1016/j.disc.2020.112200).

## Verificare

```sh
python xilon_active_core/test_core.py
cat xilon_active_core/certificates/base.xz.part-* > base.xz
cat xilon_active_core/certificates/delta.xz.part-* > delta.xz
python xilon_active_core/core_wave.py verify base.xz delta.xz
```

Arhiva de bază păstrează octeții fiecărei înregistrări, inclusiv
terminatorul de linie. Fiecare extensie îi citează digestul și conține
căile exacte ale frunzelor preluate. Verificatorul recalculează
cutiile, respinge frunzele duplicate și verifică fiecare subarbore
grefat. Cazurile parțiale rămân parțiale. Numărul 80 din testele de
prefix nu limitează domeniul exponenților.
