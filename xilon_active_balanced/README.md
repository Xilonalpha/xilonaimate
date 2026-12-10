# XILON PROOF ENGINE: barieră diadică și căutare echilibrată

Continuarea registrului de 20 de grafuri. Încercările alocă buget
ambilor copii ai unei despărțiri și alternează ordinea. Opțional,
producătorul compară semnat pragurile pe copiii potențiali sau alege o
despărțire geometrică într-un interval nelimitat. Aceste alegeri sunt
doar euristici: verificatorul recalculează fiecare limită și verifică
acoperirea ambilor copii.

## Bariera diadică

Dacă o sumă pozitivă de cel mult (m) puteri ale lui 2 este strict sub
(2^h), reprezentarea ei are cel mult (m) biți de 1, inclusiv în partea
fracționară. Cel mai mare număr diadic de acest fel este
(2^h-2^{h-m}), cu biții ocupați pe cele mai înalte (m) poziții sub prag.

La o creștere cu pragul (2^h), valoarea premergătoare este strict sub
prag. Dacă de la un nod (r) până la creștere toți pașii înmulțesc cu
(1+2^{-g_i}), și valoarea din (r) este sub prag. Numărul (m) al
termenilor pozitivi se numără direct în recurența strict anterioară.
Pentru limite inferioare certificate (L_i), o contradicție reproductibilă
este
[
  (1-2^{-m})\prod_i(1+2^{-L_i}) < 1.
]
În calcul, un (L_i) enorm poate fi înlocuit cu o limită **inferioară**
mai mică, ceea ce numai mărește membrul stâng. Nu se impune o limită
asupra exponenților din afirmație. Verificatorul Python numără termenii
recursiv și evaluează rațional produsul; producătorul C++ folosește
numărători întregi și puteri ale lui doi.

Pentru context, nu ca premise:
[Schönhage, limite inferioare pentru lanțuri de adunare](https://doi.org/10.1016/0304-3975(75)90008-0)
și [Harvey–Ginsberg, euristici de căutare](https://ijcai.org/proceedings/1995/80).
Niciun rezultat extern despre conjectură nu este folosit.

## Redare

```sh
python xilon_active_balanced/test_barrier.py
cat xilon_active_core/certificates/base.xz.part-* > base.xz
cat xilon_active_core/certificates/delta.xz.part-* > parent.xz
cat xilon_active_balanced/certificates/closed.xz.part-* > closed.xz
cat xilon_active_balanced/certificates/barrier-sample.xz.part-* > barrier-sample.xz
python xilon_active_balanced/round20.py verify base.xz parent.xz closed.xz
python xilon_active_balanced/round20.py verify base.xz parent.xz barrier-sample.xz
```

Arhiva separată cu bariera păstrează ramuri demonstrate din grafuri
încă deschise. Nu acordă credit pentru grafuri întregi. Verificatorul
reia întregul lanț de certificate părinte; fișierele vechi nu sunt modificate.
