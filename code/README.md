Projet LZMW - Algorithmique Avancée (MU4IN500), Master 1 STL, 2026/2027
Binôme : ALIOUA Chaima, TALEB Sérine

Langage : Python 3 (testé avec Python 3.13 ; compatible Python >= 3.8)
Pas de compilation, pas de Makefile.
Bibliothèques : bibliothèque standard uniquement pour compresser / decompresser
(matplotlib seulement pour tracer les courbes de l'étude expérimentale).

Utilisation (depuis ce répertoire code/) :
  ./compresser   <entree> <sortie.lzmw> [b]     (9 <= b <= 24, défaut 24)
  ./decompresser <entree.lzmw> <sortie>
Les journaux compression.txt et decompression.txt sont écrits dans le
répertoire courant.

Fichiers :
  compresser, decompresser          scripts d'appel (bash)
  compresser.py, decompresser.py    arguments, mesure du temps, journaux
  lzmw.py                           compression (trie) et décompression
  bits.py                           questions 5, 6, 7 (lecture, ecriture,
                                    ecrire_code / lire_code)
  tests/                            jeux de tests de l'énoncé
  experiences/                      étude expérimentale (questions 12 à 19) :
      preparer_corpus.py            télécharge le corpus, écrit les préfixes
                                    dans textes/
      q12.py ... q19.py             un script par question -> resultats/*.csv
                                    (la question 17 est une analyse, sans script)
      mesures_lzmw.py               compression instrumentée (phrases, nœuds,
                                    nœuds visités, position du gel)
      generateur.py                 générateur de copies modifiées (question 19)
      courbes.py                    trace toutes les figures -> figures/