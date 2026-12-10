# XILON PROOF ENGINE: despărțiri după diferențe de exponenți

Acest lot pornește din registrul verificat de 17 grafuri. În loc să
fixeze un exponent absolut, împarte o cutie după diferența între două
decalaje. Pentru exponenți întregi și pragul d, cele trei domenii
`x-y<=d-1`, `x-y=d`, `x-y>=d+1` sunt disjuncte și exhaustive.
În ramura de egalitate se obține adesea o grupare mai bună a termenilor
binari ale căror exponente diferă cu o constantă.

Kernelul de verificare reconstruiește cele trei sisteme de diferențe
în cutia inițială a frunzei. O frunză `rel-cover` se închide numai dacă
fiecare copil are un certificat complet. O frunză `rel-open` verifică
numai copiii prezenți și rămâne deschisă în registru. Niciun copil lipsă
nu este creditat. Cele două variante de căutare (proximitatea
decalajelor și reducerea posibilă a numărului de biți) sunt euristici
ale producătorului; nu modifică regulile verificatorului.

Context de metodă, nu premisă despre conjectură:
[Dechter, Meiri și Pearl, *Temporal constraint networks*](https://doi.org/10.1016/0004-3702(91)90006-6).
Inventarul omis rămâne separat.

## Redare

```sh
python xilon_active_relational/test_cover.py
cat xilon_active_core/certificates/base.xz.part-* > base.xz
cat xilon_active_core/certificates/delta.xz.part-* > parent.xz
cat xilon_active_relational/certificates/coverage.xz.part-* > coverage.xz
cat xilon_active_relational/certificates/equality.xz.part-* > equality.xz
python xilon_active_relational/round17.py verify base.xz parent.xz coverage.xz
python xilon_active_relational/round17.py verify base.xz parent.xz equality.xz
```

Arhivele de rafinare citează certificatele părinte prin digest și
reconstruiesc cutiile anterioare. Nu plafonează exponenții și nu
modifică fișierele existente. Probele finite din `probe.py` sunt utile
doar pentru orientare și nu sunt certificate.

Arhiva principală `certificates/closed.xz.part-*` se redă cu aceeași
comandă în loc de `coverage.xz`. Numai cazurile închise complet din
acea arhivă sunt scăzute în `receipt.json`; eșantioanele `coverage`
și `equality` au rapoarte separate și nu aduc credit pentru grafuri întregi.
