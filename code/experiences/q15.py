"""
Question 15 : effet de la taille maximale du dictionnaire (le paramètre b).

Le dictionnaire peut avoir au plus 2^b entrées. Quand il est plein, il est "gelé" :
on n'ajoute plus de nouvelles phrases, on utilise seulement celles qui existent déjà.

Ce fichier prend les 5 fichiers réels et pseudo-réels du corpus (les mêmes que q14),
avec des préfixes de 1, 3, 8 et 12 Mio, et b = 9, 10, 12, 14, 16, 18, 20, 22, 24.
Pour chaque préfixe et chaque b :
  - on compresse avec notre compresseur et on calcule le taux = taille compressée / n ;
  - avec compresser_avec_mesures (mesures_lzmw.py), on relève la taille finale du
    dictionnaire et la position du texte où il devient plein (-1 s'il n'est jamais plein).

Résultat : le fichier resultats/q15_corpus.csv, avec une ligne par (préfixe, b) :
  fichier ; n ; b ; taux ; taille_dico ; pos_gel
"""
import os
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))    
sys.path.insert(0, os.path.join(ICI, ".."))      
sys.path.insert(0, ICI)

from lzmw import compresser             
from mesures_lzmw import compresser_avec_mesures     
from q14 import plus_grand_prefixe    

DOSSIER_TEXTES = os.path.join(ICI, "textes")
DOSSIER_RESULTATS = os.path.join(ICI, "resultats")

MIO = 1024 * 1024
VALEUR_B = [9, 10, 12,14, 16,18, 20, 22, 24]
TAILLE_PREFIXE = [1 * MIO, 3 * MIO , 8 * MIO, 12 * MIO]

FICHIERS = ["dblp.xml.0001.1", "dblp.xml.0001.2", "dna.001.1",
            "Escherichia_Coli", "einstein.en.txt"]

def taille_compressee(texte, b):
    """Compresse `texte` avec notre compresseur et renvoie la taille du résultat."""
    dossier_tmp = tempfile.mkdtemp()
    entree = os.path.join(dossier_tmp, "prefixe.txt")
    sortie = os.path.join(dossier_tmp, "prefixe.lzmw")
    with open(entree, "wb") as f:
        f.write(texte)
    compresser(entree, sortie, b)
    taille = os.path.getsize(sortie)
    os.remove(entree)
    os.remove(sortie)
    os.rmdir(dossier_tmp)
    return taille

def main():
    os.makedirs(DOSSIER_RESULTATS, exist_ok=True)           
    sortie = os.path.join(DOSSIER_RESULTATS, "q15_corpus.csv")
    with open(sortie, "w") as csv:
        csv.write("fichier;n;b;taux;taille_dico;pos_gel\n")
        for nom in FICHIERS:
            chemin = plus_grand_prefixe(nom)
            if chemin is None:
                print(nom, ": aucun préfixe dans textes/ (lancer preparer_corpus.py)")
                continue
            with open(chemin, "rb") as f:
                texte = f.read()
            for n in TAILLE_PREFIXE:
                if n > len(texte):
                    break
                extrait = texte[:n]
                for b in VALEUR_B:
                    t = taille_compressee(extrait, b)
                    m = compresser_avec_mesures(extrait, b)
                    taux = t / n
                    taille_dico = m["taille"]
                    pos_gel = m["pos_gel"]

                    csv.write(f"{nom};{n};{b};{taux:.5f};{taille_dico};{pos_gel}\n")
                    csv.flush()
                    print(
                        f"{nom:18s} n = {n // MIO:>6d} MIO  b = {b:>2d} " f"taux = {taux:.4f}   dico = {taille_dico:>7d}    gel = {pos_gel}"
                    )

    print("Résultats écrits dans", sortie)

if __name__ == "__main__":
    main()