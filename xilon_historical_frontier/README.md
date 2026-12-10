# XILONAI: frontiere verificabile pentru ultimele grafuri istorice

Punctul de plecare este `323f9ce6d0d3d5c6bd62c6c2121b653ab0963764`.
Se reconstruiesc, din arhivele deja creditate, cele 18 grafuri și cele
34 de celule-părinte încă deschise. Dacă o celulă are subcertificate
cunoscute, programul cere numai subcelulele neînchise. Altfel, când
partiția precedentă este disponibilă, încearcă cele trei subcelule.
Un graf este recertificat numai când toate sarcinile sale restante sunt
închise, împreună cu certificatele din etapele anterioare.

## Înlocuiri multiple în polinom

Dacă matricea diferențelor certifică ambele sensuri și limitele opuse,
atunci (g_i-g_j) este fix în toată celula. Variabilele astfel legate
se grupează în componente. Alegem în fiecare componentă reprezentantul
cu decalaj minim, astfel încât (g_i=g_r+d_i) cu (d_i\ge0).
După înlocuirea (2^{-g_i}=2^{-d_i}2^{-g_r}), monomii cu același
vector de grade au un singur coeficient diadic. O variabilă reprezentantă
poate apărea de mai multe ori; gradul ei nu se reduce la 0 sau 1.
Producătorul folosește măști de câte patru biți pe grad, suficiente pentru
grade totale cel mult 11. Verificatorul grupează separat cu tuple de
indici și recalculează pozițiile binare. `matrix-prefix` și tăietura 9
nu au voie să presupună egalități care nu rezultă din geometria celulei.
Comparație metodologică, nu premisă:
[Thurber–Clift, Addition chains, vector chains, and efficient computation](https://doi.org/10.1016/j.disc.2020.112200).

## Prefixuri binare lungi

Pentru o creștere de nivel, operandul major trebuie să se afle la
distanță mai mică de un interval binar determinat de operandul minor.
Fiecare lungime de prefix până la acest prag oferă o limită exactă
asupra numărului de atomi necesari ca să formeze prefixul de biți
nenuli. Opțiunea experimentală `--long-prefix` testează până la 80 poziții,
inclusiv regimurile cu decalaje deja mari; valoarea 80 limitează numai
numărul de teste utile, nu domeniul exponenților. Arhivele acestei
etape folosesc modul implicit de 16 poziții. Pentru o arhivă produsă
cu opțiunea lungă, folosiți aceeași opțiune la reluare și verificare.

## Reluare

Un arbore parțial rămâne un certificat de acoperire **parțial**. Marcajul
`pending` definește o cutie nerezolvată, nu o respingere. Recitirea
arborelui reface exact cutiile. La reluare, copiii noi înlocuiesc numai
frunze `pending`, păstrând toate tăieturile validate anterior pe drumul
către acestea. Verificarea strictă trebuie să confirme că nicio frunză
nu mai este deschisă înainte de creditarea unei subcelule întregi.

```sh
python xilon_historical_frontier/test_frontier.py
python xilon_historical_frontier/frontier_wave.py plan > plan.jsonl
g++ -O3 -std=c++17 xilon_sorted_rises/head.cpp -lgmpxx -lgmp -o head
python xilon_historical_frontier/frontier_wave.py generate plan.jsonl "$PWD/head" > first.jsonl
python xilon_historical_frontier/frontier_wave.py generate plan.jsonl "$PWD/head" --target --nodes 68000 > second.jsonl
python xilon_historical_frontier/frontier_wave.py freeze packs first.jsonl --prefer second.jsonl
python xilon_historical_frontier/frontier_wave.py verify packs/pack-*.xz
python xilon_historical_frontier/frontier_wave.py resume packs/pack-00.xz "$PWD/head" > resumed.jsonl
```

Arhivele de pe GitHub sunt împărțite în părți numerotate: concatenați
părțile fiecărui `pack-NN.xz` în ordine. Arborii acceptați sunt verificați
independent de strategia de ramificare și de bugetul producătorului.

Pentru verificarea rapidă a celor două grafuri prioritare, concatenați
`priority/priority.xz.part-*` și rulați
`python xilon_historical_frontier/verify_priority.py priority.xz`.
Această verificare nu depinde de arhiva mare și nu creditează nicio
frontieră rămasă parțială.
