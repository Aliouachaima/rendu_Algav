"""
Question 19 (facultative) : répétitivité contrôlée.

Texte de base : le premier Mio de dblp.xml.0001.1. C'est le texte original à partir duquel
le corpus a fabriqué les fichiers dblp.xml.*, ce qui permet de comparer nos résultats
à ceux du corpus.

Avec copies_mutees (generateur.py), on fabrique des collections de copies modifiées,
puis on mesure leur taux de compression avec notre compresseur (b = 24) :
  - en fonction du taux de mutation p (0 %, 0,01 %, 0,1 %, 1 %, 2 %, 5 %, 10 %),
    avec c = 8 copies, pour le schéma 1 et le schéma 2 ;
  - en fonction du nombre de copies c (1, 2, 4, 8, 16), avec p = 0,1 % et le schéma 1.

Résultats : resultats/q19_mutations.csv et resultats/q19_copies.csv,
avec une ligne par collection : schema ; c ; p ; n ; taux
"""
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))     # le dossier de ce script : code/experiences/
sys.path.insert(0, ICI)
from generateur import copies_mutees                  # noqa: E402
from q14 import taille_compressee                     # noqa: E402

DOSSIER_TEXTES = os.path.join(ICI, "textes")
DOSSIER_RESULTATS = os.path.join(ICI, "resultats")
MIO = 2 ** 20
VALEURS_P = [0, 0.0001, 0.001, 0.01, 0.02, 0.05, 0.1]     # 0 %, 0,01 %, 0,1 %, 1 %, 2 %, 5 %, 10 %
VALEURS_C = [1, 2, 4, 8, 16]


# Renvoie le taux de compression de `texte` avec notre compresseur (b = 24)
def taux(texte):
    return taille_compressee(texte) / len(texte)


def main():
    """Fabrique les collections avec copies_mutees, mesure leur taux et écrit les deux CSV."""
    with open(os.path.join(DOSSIER_TEXTES, "dblp.xml.0001.1_1M"), "rb") as f:
        base = f.read(MIO)                           # le texte de base : 1 Mio
    os.makedirs(DOSSIER_RESULTATS, exist_ok=True)

    # 1) Influence du taux de mutation p : c = 8 copies, schémas 1 et 2
    with open(os.path.join(DOSSIER_RESULTATS, "q19_mutations.csv"), "w") as csv:
        csv.write("schema;c;p;n;taux\n")
        for schema in (1, 2):
            for p in VALEURS_P:
                texte = copies_mutees(base, 8, p, schema)
                t = taux(texte)
                csv.write(f"{schema};8;{p};{len(texte)};{t:.5f}\n")
                csv.flush()
                print(f"schéma {schema}   c = 8   p = {p * 100:5.2f} %   taux = {t:.4f}")

    # 2) Influence du nombre de copies c : p = 0,1 %, schéma 1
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