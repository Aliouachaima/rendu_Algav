#!/usr/bin/env python3
import os
import sys
import time

from lzmw import decompresser


def erreur(message):
    print("decompresser : " + message, file=sys.stderr)
    print("Usage : decompresser <entree.lzmw> <sortie>", file=sys.stderr)
    sys.exit(1)


def main():
    # 1. lire et verifier les arguments
    if len(sys.argv) != 3:
        erreur("nombre d'arguments incorrect")
    fichier_entree = sys.argv[1]
    fichier_sortie = sys.argv[2]
    if not os.path.isfile(fichier_entree):
        erreur("fichier introuvable : " + fichier_entree)

    # 2. decompresser en mesurant le temps
    debut = time.perf_counter()
    decompresser(fichier_entree, fichier_sortie)
    temps_ms = (time.perf_counter() - debut) * 1000

    # 3. ecrire une ligne dans le journal decompression.txt
    taille_in = os.path.getsize(fichier_entree)
    taille_out = os.path.getsize(fichier_sortie)
    ligne = f"{fichier_entree};{fichier_sortie};{taille_in};{taille_out};{temps_ms:.3f}\n"
    with open("decompression.txt", "a") as journal:
        journal.write(ligne)


if __name__ == "__main__":
    main()