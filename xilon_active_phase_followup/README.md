# XILON PROOF ENGINE: comparații între faze

Continuare independentă a registrului de 27 de grafuri din
`xilon_active_phase/receipt.json`. Niciun caz din cele trei deja închise în
acel lot nu poate fi creditat din nou. Miza rămâne limita 512, nu plafonarea
exponenților. Inventarul omis este separat.

## Regula de raport

Fie două faze obligatorii: (U_u\ge H) și (U_v<K), cu pragurile (H,K>0).
Atunci (K U_u - H U_v>0). O limită superioară exactă nepozitivă pentru
această diferență contrazice fazele împreună, chiar dacă fiecare dintre ele
este încă posibilă la o extremitate a celulei. Dacă un nod domină ambele
valori în graful de dependențe, factorul său (U_r) este strict pozitiv;
îl putem anula înaintea comparării. Grupăm termenii identici cu semne
opuse, apoi luăm limita superioară exactă a diferenței rămase. Regula
folosește cele două perechi de praguri de creștere binară, 2 și 4. Indexul
creșterii din registru este zero-based; indexul valorii din recurență este
cu o unitate mai mare.

Producătorul recalculează dominatorul prin intersecția mulțimilor
părinților. Verificatorul îl reconstruiește separat, prin eliminarea
nodului și un test de accesibilitate. Verificatorul reconstruiește apoi
polinoamele, semnele coeficienților și limitele exacte. O etichetă din
certificat nu conține o afirmație despre aritmetică pe care verificatorul
trebuie să o creadă. Despărțirile și intervalele vechi sunt reluate
integral pentru fiecare graf certificat.

Pentru context, nu ca premisă, vezi
[Thurber–Clift, lanțuri de adunare și lanțuri vectoriale](https://doi.org/10.1016/j.disc.2020.112200)
și [Schönhage, limite inferioare pentru lanțuri de adunare](https://doi.org/10.1016/0304-3975(75)90008-0).
Rezultatul extern al lui Clift nu este folosit.

## Redare

```sh
python xilon_active_phase_followup/test_ratio.py
cat xilon_active_core/certificates/base.xz.part-* > base.xz
cat xilon_active_core/certificates/delta.xz.part-* > parent.xz
cat xilon_active_phase_followup/certificates/followup.xz.part-* > followup.xz
python xilon_active_phase_followup/phase_portfolio.py verify base.xz parent.xz followup.xz
```

Arhivele de bază sunt neschimbate. Noul lot le citează prin digest și
înlocuiește doar frunze rămase deschise în cutiile lor exacte.

Arhiva separată `certificates/ratio-sample.xz.part-00` se verifică prin aceeași
comandă în loc de `followup.xz`. Ea închide o ramură prin regula de raport, nu
un graf întreg. Cele patru grafuri închise în arhiva principală nu sunt
atribuite noii reguli.
