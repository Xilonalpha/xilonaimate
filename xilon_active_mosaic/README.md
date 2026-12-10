# XILON PROOF ENGINE: mozaic de certificate

Continuare a registrului de 23 de grafuri. Fiecare încercare folosește
aceleași cutii de exponenți moștenite. O căutare în ordine inversă a
copiilor poate închide ramuri pe care căutarea inițială nu le atinge în
bugetul ei. Proba nu își schimbă domeniul când se schimbă ordinea.

Pentru aceeași frunză deschisă, păstrăm certificatul cu mai puține ramuri
neînchise. Dacă două încercări au același raționament local și aceeași
despărțire exactă, putem alege independent certificatul mai bun pentru
fiecare copil. Verificarea aritmetică nu se bazează pe alegerea
producătorului. Kernelul reia de la modelul inițial, reconstruiește
căile și cutiile vechi și verifică fiecare subarbore nou. O frunză
deschisă nesubstituită rămâne deschisă. Producătorii pot sugera și
restricția unui arbore la o cutie mai mică; acea restricție nu este o
regulă acceptată de kernel și trebuie reverificată aritmetic integral.

Nodurile `phase-pair` folosesc numai comparația algebrică dintre
pragurile binare din etapa anterioară și valorile normalizate ale
grafului. Niciun rezultat extern despre conjectură nu este folosit.
Inventarul omis rămâne separat.

## Redare

```sh
python xilon_active_mosaic/test_mosaic.py
cat xilon_active_core/certificates/base.xz.part-* > base.xz
cat xilon_active_core/certificates/delta.xz.part-* > parent.xz
cat xilon_active_mosaic/certificates/mosaic.xz.part-* > mosaic.xz
python xilon_active_mosaic/mosaic.py verify base.xz parent.xz mosaic.xz
```

Arhivele anterioare rămân neschimbate; noul registru citează digestul
exact al registrului de 23 de grafuri înainte de a scădea cazurile
certificate.
