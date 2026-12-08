# AURA internetkalender – 8310 Tranbjerg J

Abonnér: https://mgrantzau.github.io/ics/aura-tranbjerg.ics

GitHub Actions henter https://www.aura.dk/driftsinfo/internet/ hver time (minut 27; GitHub kan forsinke kørsler). Kalenderappen bestemmer, hvornår abonnementet opdateres.

Kun planlagte, ikke afsluttede meldinger med 8310 Tranbjerg J i feltet Berørte medtages. Meldinger kan ligge under aktuelle afbrydelser, selvom de er planlagte. Afsluttede og fjernede meldinger forsvinder ved næste succesfulde opdatering.

Datoer kommer fra AURAs startDate/endDate, og timer fra Info-feltets udtrykkelige servicevindue. Midnatsværdierne er datoer, ikke afbrydelsestider. Kalenderen bruger Europe/Copenhagen inklusive sommer-/vintertid. Servicevinduet er ikke en garanti for, at forbindelsen er afbrudt hele perioden.

Titlen er Aura planlagt afbrydelse (årsag), og DESCRIPTION er Info fra siden. Stabile UID'er forhindrer dubletter ved opdateringer. Manglende/uklare tider eller ændret kildestruktur stopper publiceringen, så seneste succesfulde fil bevares. Ved fejl kan abonnementet derfor være forældet; kontrollér workflow og kildeside.

Hele scriptet ligger i generate_aura_ics.py og bruger kun Python-standardbiblioteket. Kør fra repository-roden:

```sh
python3 -m unittest -v test_generate_aura_ics.py
python3 generate_aura_ics.py
```
