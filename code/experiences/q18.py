"""
Question 18 : l'ADN, comparé au codage trivial sur 2 bits par base.

L'ADN s'écrit avec 4 lettres (A, C, G, T). Donc on peut coder chaque lettre sur 2 bits
au lieu de 8 ("codage trivial"), ce qui donne toujours un taux de 2/8 = 0,25.

Ce fichier prend les 2 collections de génomes du corpus : Escherichia_Coli et influenza
(préfixes fabriqués par preparer_corpus.py). Pour chaque fichier, on prend des préfixes
de taille n allant de 1 Kio à 16 Mio (1 Kio, 1,5 Kio, 2 Kio, 3 Kio, 4 Kio, ...), on les
compresse avec notre compresseur (b = 24) et on calcule le taux = taille compressée / n.
On cherche ensuite la plus petite taille n où LZMW fait mieux que 0,25.

Résultat : le fichier resultats/q18_adn.csv, avec une ligne par préfixe :
  fichier ; n ; taille_compressee ; taux ; meilleur_que_2_bits
"""
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from q14 import plus_grand_prefixe, taille_compressee     # noqa: E402

DOSSIER_RESULTATS = os.path.join(ICI, "resultats")
FICHIERS = ["Escherichia_Coli", "influenza"]
TAUX_2_BITS = 2 / 8                                  # 2 bits par base au lieu de 8 : 0,25
KIO = 1024
# Tailles mesurées : de 1 Kio à 16 Mio (1, 1,5, 2, 3, 4, 6 Kio, ...), pour trouver
# précisément la taille où LZMW devient meilleur que le codage sur 2 bits
TAILLES = sorted([2 ** e for e in range(10, 25)] + [3 * 2 ** e for e in range(9, 23)])


def main():
    """Pour chaque fichier et chaque taille, écrit une ligne dans q18_adn.csv,
    puis affiche la première taille où LZMW fait mieux que le codage sur 2 bits."""
    os.makedirs(DOSSIER_RESULTATS, exist_ok=True)
    sortie = os.path.join(DOSSIER_RESULTATS, "q18_adn.csv")
    with open(sortie, "w") as csv:
        csv.write("fichier;n;taille_compressee;taux;meilleur_que_2_bits\n")
        for nom in FICHIERS:
            chemin = plus_grand_prefixe(nom)
            if chemin is None:
                print(nom, ": aucun préfixe dans textes/ (lancer preparer_corpus.py)")
                continue
            with open(chemin, "rb") as f:
                texte = f.read()
            premiere_taille = -1                     # première taille où LZMW < 0,25 (-1 = jamais)
            for n in TAILLES:
                if n > len(texte):
                    break
                t = taille_compressee(texte[:n])
                taux = t / n
                meilleur = taux < TAUX_2_BITS
                if meilleur and premiere_taille == -1:
                    premiere_taille = n
                csv.write(f"{nom};{n};{t};{taux:.5f};{meilleur}\n")
                csv.flush()
                print(f"{nom:18s} n = {n / KIO:>8g} Kio   taux = {taux:.4f}   "
                      f"{'meilleur' if meilleur else 'moins bon'} que 2 bits/base")
            if premiere_taille == -1:
                print(f"   -> {nom} : LZMW ne fait jamais mieux que 2 bits/base jusqu'à {len(texte) / KIO:g} Kio")
            else:
                print(f"   -> {nom} : LZMW fait mieux que 2 bits/base à partir de {premiere_taille / KIO:g} Kio")
    print("Résultats écrits dans", sortie)


if __name__ == "__main__":
    main()