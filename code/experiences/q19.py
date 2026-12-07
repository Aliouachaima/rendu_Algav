"""Question 19 (facultative) : répétitivité contrôlée.

Usage (depuis le dossier code/experiences/, après preparer_corpus.py) :
    python q19.py

Texte de base : le premier Mio de dblp.xml.0001.1, c'est-à-dire le texte original à partir
duquel le corpus a fabriqué les fichiers dblp.xml.* (ce qui permet de comparer nos résultats
à ceux du corpus). Avec generateur.py, on fabrique des collections de copies modifiées et
on mesure leur taux de compression (b = 24) :
  - en fonction du taux de mutation p (de 0 à 10 %), avec c = 8 copies, schémas 1 et 2 ;
  - en fonction du nombre de copies c (1 à 16), avec p = 0,1 %, schéma 1.
Résultats dans resultats/q19_mutations.csv et resultats/q19_copies.csv.
"""
import os

from generateur import copies_mutees
from mesures_lzmw import compresser_avec_mesures

ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER_TEXTES = os.path.join(ICI, "textes")
DOSSIER_RESULTATS = os.path.join(ICI, "resultats")
MIO = 2 ** 20
VALEURS_P = [0, 0.0001, 0.001, 0.01, 0.02, 0.05, 0.1]     # 0 %, 0,01 %, 0,1 %, 1 %, 2 %, 5 %, 10 %
VALEURS_C = [1, 2, 4, 8, 16]


def taux(texte):
    return compresser_avec_mesures(texte, 24)["taille_compressee"] / len(texte)


def main():
    with open(os.path.join(DOSSIER_TEXTES, "dblp.xml.0001.1_1M"), "rb") as f:
        base = f.read(MIO)
    os.makedirs(DOSSIER_RESULTATS, exist_ok=True)

    with open(os.path.join(DOSSIER_RESULTATS, "q19_mutations.csv"), "w") as csv:
        csv.write("schema;c;p;n;taux\n")
        for schema in (1, 2):
            for p in VALEURS_P:
                texte = copies_mutees(base, 8, p, schema)
                t = taux(texte)
                csv.write(f"{schema};8;{p};{len(texte)};{t:.5f}\n")
                csv.flush()
                print(f"schéma {schema}   c = 8   p = {p * 100:5.2f} %   taux = {t:.4f}")

    with open(os.path.join(DOSSIER_RESULTATS, "q19_copies.csv"), "w") as csv:
        csv.write("schema;c;p;n;taux\n")
        for c in VALEURS_C:
            texte = copies_mutees(base, c, 0.001, 1)
            t = taux(texte)
            csv.write(f"1;{c};0.001;{len(texte)};{t:.5f}\n")
            csv.flush()
            print(f"schéma 1   c = {c:2d}   p =  0.10 %   taux = {t:.4f}")
    print("Résultats écrits dans", DOSSIER_RESULTATS)


if __name__ == "__main__":
    main()