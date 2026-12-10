# XILONAI: decalaje implicate și rafinarea celulelor istorice

Punct de plecare: commitul `e76498d5ae3110dbfab7bdb542fff1abe5b77e1c`.
Cele 30 de grafuri istorice au 55 de celule-părinte încă deschise.
Nicio celulă deja creditată nu intră în plan. Cele șapte grafuri care
mai au o singură celulă sunt poziționate primele.

Fie (g_i-g_j\le c_{ij}) o restricție a celulei. Însumarea pe un drum
dă (g_i-g_j\le C_{ij}), unde (C_{ij}) este cea mai mică sumă găsită.
Dacă într-o ramură impunem (g_i\ge z+1), toate limitele de jos
corespunzătoare cresc simultan la minimum (z+1-C_{ij}). Analog,
(g_i\le z-1) permite micșorarea limitelor de sus la (z-1+C_{ji}).
Un drum închis cu sumă negativă certifică imposibilitatea geometrică.
Producătorul folosește Floyd–Warshall, verificatorul recalculează matricea
prin relaxări Bellman–Ford independente. La tăietura 8, verificatorul
confirmă fie contradicția cu o limită deja stabilită, fie ratarea unui
prag de fază după evaluarea colțului comun al celulei. Recurența este
monotonă: fiecare coeficient al polinomului normalizat este nenegativ.
Nu se presupune că exponenții unui colț reprezintă un lanț realizabil.

Dacă o celulă-părinte nu se închide direct, încercăm o partiție exactă.
Pentru diferența (d\ge2) deja impusă, folosim (d=2,d=3,d\ge4).
Pentru o celulă cu diferența fixată la 0 sau 1, alegem, dacă există,
o altă pereche adiacentă ordonată și separăm 0, 1, cel puțin 2.
În ramurile cu egalitate extindem substituția diadică până la diferența
3; ultima pereche de restricții opuse certifică egalitatea folosită.
Sunt necesare toate cele trei subcertificate ca să închidem o celulă
părinte prin această partiție. În lipsa lor, cele validate se conservă
pentru continuare, nu se creditează ca grafuri.

Comparație de metode: [Dechter, Meiri și Pearl, Temporal Constraint
Networks](https://doi.org/10.1016/0004-3702(91)90006-6). Nu folosim o teoremă
externă despre Knuth–Stolarsky.

## Reproducere

```sh
python xilon_historical_offsets/test_offsets.py
python xilon_historical_offsets/offset_wave.py plan > offsets-plan.jsonl
g++ -O3 -std=c++17 xilon_sorted_rises/head.cpp -lgmpxx -lgmp -o head
python xilon_historical_offsets/offset_wave.py produce offsets-plan.jsonl "$PWD/head" > offsets.jsonl
python xilon_historical_offsets/offset_wave.py freeze packs offsets.jsonl
python xilon_historical_offsets/offset_wave.py verify packs/pack-*.xz
```

Arhivele publicate sunt împachetate pe opt fire. Concatenați părțile
fiecărui `pack-NN.xz` în ordine. Subcomanda `remaining` reconstruiește
celulele restante din certificatele publicate și verifică digesturile.
