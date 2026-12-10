# XILON PROOF ENGINE: ramurile complementare ale unei egalități

Continuare a registrului verificat de 14 grafuri. Când egalitatea
(g_u-g_v=d) este deja certificată, căutarea reia doar inegalitățile
stricte. Pentru exponenți întregi, acestea se scriu
(g_u-g_v\le d-1) și (g_u-g_v\ge d+1). Nu presupunem că certificatul
egalității implică vreuna dintre ele.

La nevoie, fiecare ramură strictă este împărțită din nou după diferență.
Copiii moștenesc toate inegalitățile părinților și intervalele exacte.
Putem combina copiii demonstrați de căutări diferite numai dacă
despărțirea este aceeași; un copil existent nu se înlocuiește.
Verificatorul reconstruiește din nou toate inegalitățile și acceptă un
graf închis numai dacă nu mai are nicio frunză deschisă.

Căutarea pe benzi de exponenți folosește despărțiri exacte ale
intervalelor, inclusiv ultimul interval nemărginit acolo unde există.
Niciun rezultat extern despre conjectură nu este folosit.
Pentru context privind relațiile dintre diferențe, vezi
[Dechter, Meiri și Pearl, *Temporal constraint networks*](https://doi.org/10.1016/0004-3702(91)90006-6).

## Redare

```sh
python xilon_active_complement/test_arms.py
cat xilon_active_core/certificates/base.xz.part-* > base.xz
cat xilon_active_core/certificates/delta.xz.part-* > parent.xz
cat xilon_active_complement/certificates/closed.xz.part-* > closed.xz
python xilon_active_complement/round14.py verify base.xz parent.xz closed.xz
```

Arhivele de bază sunt neschimbate. Registrul nou citează versiunea
anterioară prin SHA-256. Inventarul omis rămâne separat.

Opțional, `sharded.py base.xz parent.xz closed.xz` verifică mai
multe cutii părinte în paralel, cu aceleași teste aritmetice exacte.
