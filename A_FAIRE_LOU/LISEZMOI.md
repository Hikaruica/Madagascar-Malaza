# À faire par Lou – maintenant

Ce dossier ne contient **que** ce que tu dois faire maintenant.

## Une seule tâche : lire 157 vignettes et remplir un tableau

1. **Regarde les planches dans l'ordre** : `4_LOU_A_LIRE_01.png`, puis `_02`, … jusqu'à `_07` (25 vignettes par planche, la dernière en a 7).
   Chaque vignette porte une étiquette L001, L002… La croix jaune est le candidat. Barre d'échelle = 50 m, nord en haut.
2. **Remplis** `4_LOU_A_REMPLIR_zone_6x6.csv`, **une ligne par étiquette** :
   - `code` : `1` = site à fossé sous la croix ; `D` = site à fossé à côté ; `0` = pas de site ; `?` = je ne sais pas ;
   - `direction` : seulement pour un `D` (N, NE, E, SE, S, SW, W, NW) ;
   - `commentaire` : facultatif.
3. **Ouvre le CSV avec le Bloc-notes** (clic droit → Ouvrir avec → Bloc-notes), **pas avec Excel** : Excel range tout dans une colonne et enregistre ailleurs.
   Tape le code entre les virgules. Exemple pour un site au nord-est : `L001,1,D,NE,` ; pour rien : `L002,1,0,,`.
   Enregistre (Ctrl + S) au même endroit.
4. Dis à Claude : « J'ai rempli A_FAIRE_LOU/4_LOU_A_REMPLIR_zone_6x6.csv ».

**N'ouvre pas** `01_remote_sensing/resultats/cle_planche_4_lou.csv` ni les fichiers `lecture_verificateur_*` : ta lecture doit rester à l'aveugle.

## Déjà fait (rien à faire)
- `01_remote_sensing/resultats/lecture_lou_mahitsy_nw.xlsx` (61 candidats de Mahitsy NW)
- `01_remote_sensing/resultats/1_LOU_A_REMPLIR_M013_M014.csv`
- `01_remote_sensing/resultats/2_LOU_A_REMPLIR_option_a.csv`
