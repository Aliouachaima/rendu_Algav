"""
Question 16 : performances (temps, mémoire, noeuds visités).

Ce fichier prend tous les préfixes du dossier textes/ (1, 2, 4, 8 et 16 Mio des 8 fichiers).
Pour chaque préfixe, il mesure :
  - le temps de compression et le temps de décompression (en ms) ;
  - la mémoire maximale utilisée par la compression et par la décompression (en Mo) ;
  - le nombre moyen de nœuds du trie visités par octet pendant la recherche des phrases
    (compté avec compresser_avec_mesures de mesures_lzmw.py).

Chaque compression et chaque décompression est lancée dans un nouveau programme Python,
pour que la mémoire mesurée soit seulement celle de cette opération.

Résultat : le fichier resultats/q16_perf.csv, avec une ligne par préfixe :
  fichier ; n ; t_comp_ms ; t_decomp_ms ; mem_comp_mo ; mem_decomp_mo ; visites_par_octet
"""
import json
import os
import subprocess
import sys
import tempfile
import time

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, ".."))      
from lzmw import compresser, decompresser     

DOSSIER_TEXTES = os.path.join(ICI, "textes")
DOSSIER_RESULTATS = os.path.join(ICI, "resultats")


def memoire_max_mo():
    """Mémoire maximale utilisée jusqu'ici par ce processus, en Mo (-1 si on ne sait pas la mesurer)."""
    try:
        import resource                              # n'existe pas sous Windows
    except ImportError:
        return -1
    m = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform == "darwin":                     # macOS : en octets
        return m / 2 ** 20
    return m / 2 ** 10                               # Linux : en Kio


def mesure_compression(entree, sortie):
    """Exécutée dans un processus séparé : compresse et renvoie temps, mémoire et visites."""
    from mesures_lzmw import compresser_avec_mesures
    debut = time.perf_counter()
    compresser(entree, sortie, 24)
    temps_ms = (time.perf_counter() - debut) * 1000
    memoire = memoire_max_mo()                       # mesurée AVANT le calcul des visites
    with open(entree, "rb") as f:
        texte = f.read()
    visites = compresser_avec_mesures(texte, 24)["visites"]
    return {"t_ms": temps_ms, "mem_mo": memoire, "visites": visites}


def mesure_decompression(entree, sortie):
    """Exécutée dans un processus séparé : décompresse et renvoie temps et mémoire."""
    debut = time.perf_counter()
    decompresser(entree, sortie)
    temps_ms = (time.perf_counter() - debut) * 1000
    return {"t_ms": temps_ms, "mem_mo": memoire_max_mo()}


def lancer(operation, entree, sortie):
    """Relance ce script dans un nouveau processus Python pour une seule opération."""
    r = subprocess.run([sys.executable, os.path.abspath(__file__), operation, entree, sortie],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def liste_des_prefixes():
    prefixes = []
    for nom_prefixe in os.listdir(DOSSIER_TEXTES):
        if nom_prefixe.startswith("."):
            continue
        chemin = os.path.join(DOSSIER_TEXTES, nom_prefixe)
        prefixes.append((nom_prefixe.rsplit("_", 1)[0], os.path.getsize(chemin), chemin))
    prefixes.sort()
    return prefixes


def main():
    os.makedirs(DOSSIER_RESULTATS, exist_ok=True)
    sortie_csv = os.path.join(DOSSIER_RESULTATS, "q16_perf.csv")
    dossier_tmp = tempfile.mkdtemp()
    compresse = os.path.join(dossier_tmp, "prefixe.lzmw")
    retrouve = os.path.join(dossier_tmp, "prefixe.txt")
    with open(sortie_csv, "w") as csv:
        csv.write("fichier;n;t_comp_ms;t_decomp_ms;mem_comp_mo;mem_decomp_mo;visites_par_octet\n")
        for nom, n, chemin in liste_des_prefixes():
            c = lancer("compression", chemin, compresse)
            d = lancer("decompression", compresse, retrouve)
            vpo = c["visites"] / n
            csv.write(f"{nom};{n};{c['t_ms']:.1f};{d['t_ms']:.1f};{c['mem_mo']:.1f};"
                      f"{d['mem_mo']:.1f};{vpo:.4f}\n")
            csv.flush()
            print(f"{nom:18s} n = {n // 2 ** 20:>2d} Mio   compression {c['t_ms'] / 1000:6.2f} s "
                  f"({c['mem_mo']:6.0f} Mo)   décompression {d['t_ms'] / 1000:6.2f} s "
                  f"({d['mem_mo']:5.0f} Mo)   visites/octet {vpo:.3f}")
    for f in (compresse, retrouve):
        if os.path.exists(f):
            os.remove(f)
    os.rmdir(dossier_tmp)
    print("Résultats écrits dans", sortie_csv)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "compression":
        print(json.dumps(mesure_compression(sys.argv[2], sys.argv[3])))
    elif len(sys.argv) == 4 and sys.argv[1] == "decompression":
        print(json.dumps(mesure_decompression(sys.argv[2], sys.argv[3])))
    else:
        main()