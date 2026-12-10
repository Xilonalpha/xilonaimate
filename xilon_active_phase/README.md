# XILON PROOF ENGINE: faze comune pe frontiera activă

Acest lot pornește de la registrul verificat de 30 de grafuri din
`xilon_active_core`. Nu modifică certificatele existente și nu folosește
rezultatul extern al lui Clift. Pragul certificat este 512; auditul istoric și
inventarul configurațiilor omise rămân separate.

## Metodă

Pentru o distanță certificată (d_{iv}) cu (g_i-g_v\le d_{iv}), ipoteza
(g_i\ge s) implică (g_v\ge s-d_{iv}). Analog, (g_i\le s) implică
(g_v\le s+d_{vi}). Intersectăm aceste restricții cu toate limitele din
celulă înainte de a evalua faza. Dacă intersecția este vidă sau o fază impune
un prag imposibil chiar la punctul cel mai favorabil, întregul semispațiu
considerat se poate elimina. Recurența normalizată este monoton descrescătoare
în fiecare decalaj. Prin urmare, direcția fiecărei căutări este justificată
de monotonie; decizia din certificat nu depinde de euristică sau de cât de
aproape este tăietura de optim. Evaluările producătorului sunt întregi
(GMP); verificatorul reconstruiește căile prin Bellman–Ford și recalculează
inegalitățile diadice exact. Punctele care depășesc bugetul aritmetic nu
autorizează nicio eliminare.

Producătorul caută tăieturi mai tari acolo unde o tăietură la marginea
celulei este deja cunoscută. El compară și efectul unor împărțiri asupra
ambilor copii. Această alegere schimbă numai ordinea de căutare; verificatorul
acceptă o ramificare doar dacă ambii copii acoperă exact părintele.

Context de metodă: [Dechter, Meiri și Pearl, *Temporal constraint networks*](https://doi.org/10.1016/0004-3702(91)90006-6)
și [Thurber–Clift, *Addition chains, vector chains, and efficient computation*](https://doi.org/10.1016/j.disc.2020.112200).
Niciun rezultat extern despre conjectură nu este o premisă a certificatelor.

## Redare independentă

```sh
python xilon_active_phase/test_phase.py
cat xilon_active_core/certificates/base.xz.part-* > base.xz
cat xilon_active_core/certificates/delta.xz.part-* > parent.xz
cat xilon_active_phase/certificates/phase.xz.part-* > phase.xz
python xilon_active_phase/phase_wave.py verify base.xz parent.xz phase.xz
```

Arhiva nouă citează fiecare înregistrare părinte prin SHA-256 și păstrează
numai subarborii noi. Verificatorul pornește din modelul grafului, reia
certificatul anterior și acceptă adăugiri numai la căile încă deschise, cu
intervalele moștenite. O cale deschisă care lipsește din arhivă nu este
eliminată. Niciun exponent nu este plafonat în enunțul verificat.

Pentru producător: generați sursa din versiunea nemodificată cu
`python xilon_active_phase/phase_search.py phase.cpp`, compilați cu
`g++ -O3 -std=c++17 phase.cpp -lgmpxx -lgmp -o head-phase` și folosiți
modul `rise-core-phase` în protocolul producătorului din `xilon_active_core`.
