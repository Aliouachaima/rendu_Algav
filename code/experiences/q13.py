"""
Question 13 : nombre de phrases sur les fichiers artificiels.

Ce fichier prend les 3 fichiers artificiels du corpus : fib41 (Fibonacci),
tm29 (Thue-Morse) et rs.13 (Rudin-Shapiro). Des textes très répétitifs,
écrits avec seulement 2 lettres.

Pour chaque fichier, on prend des préfixes de taille n = 1 Kio, 2 Kio, 4 Kio, ...
en doublant n jusqu'à 16 Mio. Pour chaque préfixe, on fait la compression avec
compresser_avec_mesures (fichier mesures_lzmw.py : c'est la même compression que
lzmw.py, mais elle n'écrit pas de fichier et elle compte des choses). On relève :
  - k : le nombre de phrases (= nombre de codes écrits) ;
  - noeuds : le nombre de noeuds du trie à la fin.

On compare k à log_phi(n) (la borne de la question 4) et noeuds à n + 257
(la borne de la question 3).

Résultat : le fichier resultats/q13_artificiels.csv, avec une ligne par préfixe :
  fichier ; n ; k ; noeuds ; log_phi_n
"""

import math
import os

from mesures_lzmw import compresser_avec_mesures

ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER_TEXTES = os.path.join(ICI, "textes")
DOSSIER_RESULTATS = os.path.join(ICI, "resultats")
FICHIERS = ["fib41", "tm29", "rs.13"]
PHI = (1 + math.sqrt(5)) / 2                       # le nombre d'or

def plus_grand_prefixe(nom):

    meilleur = None
    for nom_prefixe in os.listdir(DOSSIER_TEXTES):
        if nom_prefixe.rsplit("_", 1)[0] == nom:
            chemin = os.path.join(DOSSIER_TEXTES, nom_prefixe)
            if meilleur is None or os.path.getsize(chemin) > os.path.getsize(meilleur):
                meilleur = chemin
    return meilleur

def main():
    os.makedirs(DOSSIER_RESULTATS, exist_ok=True)
    sortie = os.path.join(DOSSIER_RESULTATS, "q13_artificiels.csv")
    with open(sortie, "w") as csv:
        csv.write("fichier;n;k;noeuds;log_phi_n\n")
        for nom in FICHIERS:
            chemin = plus_grand_prefixe(nom)
            if chemin is None:
                print(nom, ": aucun préfixe dans textes/ (lancer preparer_corpus.py)")
                continue
            with open(chemin, "rb") as f:
                texte = f.read()
            n = 1024                                 # on commence à 1 Kio
            while n <= len(texte):
                m = compresser_avec_mesures(texte[:n], 24)
                log_phi_n = math.log(n) / math.log(PHI)
                csv.write(f"{nom};{n};{m['k']};{m['noeuds']};{log_phi_n:.2f}\n")
                csv.flush()
                print(f"{nom:6s} n = {n:>9d}   k = {m['k']:>4d}   log_phi(n) = {log_phi_n:5.1f}"
                      f"   noeuds = {m['noeuds']:>9d}   n + 257 = {n + 257:>9d}")
                n = n * 2                            # 1 Kio, 2 Kio, 4 Kio, ...
    print("Résultats écrits dans", sortie)


if __name__ == "__main__":
    main()
