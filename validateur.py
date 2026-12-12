#!/usr/bin/env python3
"""Validateur du projet LZMW (Algorithmique Avancée).

Usage :  python3 validateur.py <rendu>

<rendu> est soit le répertoire de votre projet, soit l'archive (.zip, .tar.gz,
.tgz) que vous allez déposer. Le validateur vérifie que votre rendu pourra être
analysé par le testeur automatique :
  1. structure du rendu : répertoire `code/`, scripts `compresser` et
     `decompresser` exécutables, README, compilation par `make` s'il y a un Makefile ;
  2. format des fichiers produits par `compresser` sur quelques entrées
     (fichier vide, texte, octets quelconques, plusieurs valeurs de b) :
     premier octet égal à b, taille cohérente avec le nombre de codes annoncé ;
  3. format des lignes ajoutées à compression.txt et decompression.txt ;
  4. `decompresser` accepte les fichiers produits et se termine sans erreur ;
  5. un appel incorrect renvoie un code d'erreur.

Le validateur NE vérifie PAS que la compression est correcte : c'est à vous de
le faire (jeux de tests de l'énoncé). Le testeur, lui, vérifiera l'exactitude
des fichiers produits sur de nombreux tests. Votre projet est copié dans un
répertoire temporaire : il n'est pas modifié.
Seule la bibliothèque standard de Python (>= 3.8) est utilisée.
"""
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import zipfile

B_DEFAUT = 24
DELAI_MAKE = 300          # secondes
DELAI_COMMANDE = 60       # secondes, par appel de compresser / decompresser

RE_ENTIER = re.compile(r"^\d+$")
RE_TAUX = re.compile(r"^\d+\.\d{5}$")
RE_TEMPS = re.compile(r"^\d+(\.\d+)?$")


# --------------------------------------------------------------------------
# Résultats
# --------------------------------------------------------------------------
class Rapport:
    """Accumule les vérifications : (catégorie, nom, réussi, message)."""

    def __init__(self, verbeux=True):
        self.lignes = []
        self.verbeux = verbeux

    def verifier(self, categorie, nom, ok, message=""):
        self.lignes.append((categorie, nom, bool(ok), "" if ok else message))
        if self.verbeux:
            etat = "OK    " if ok else "ÉCHEC "
            print(f"  [{etat}] {nom}" + (f" : {message}" if message and not ok else ""))
        return ok

    def info(self, message):
        if self.verbeux:
            print(message)

    def bilan(self, categorie=None):
        l = [x for x in self.lignes if categorie is None or x[0] == categorie]
        return sum(1 for x in l if x[2]), len(l)


# --------------------------------------------------------------------------
# Rendu : extraction, localisation du code, compilation
# --------------------------------------------------------------------------
def extraire(rendu, destination):
    """Extrait l'archive `rendu` dans `destination` (ou copie le répertoire)."""
    if os.path.isdir(rendu):
        shutil.copytree(rendu, destination, symlinks=True)
    elif zipfile.is_zipfile(rendu):
        with zipfile.ZipFile(rendu) as z:
            for info in z.infolist():
                z.extract(info, destination)
                # restaure les droits d'exécution enregistrés dans l'archive
                droits = (info.external_attr >> 16) & 0o777
                if droits:
                    os.chmod(os.path.join(destination, info.filename), droits)
    elif tarfile.is_tarfile(rendu):
        with tarfile.open(rendu) as t:
            membres = [m for m in t.getmembers()
                       if not (m.name.startswith("/") or ".." in m.name.split("/"))]
            options = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
            t.extractall(destination, members=membres, **options)
    else:
        raise ValueError(f"{rendu} n'est ni un répertoire, ni une archive zip ou tar")


def trouver_code(racine):
    """Renvoie (répertoire contenant le script `compresser`, conforme).

    `conforme` indique si ce répertoire s'appelle `code` et se trouve à la
    racine de l'archive (ou dans l'unique dossier de premier niveau).
    """
    candidats = []
    for d, sous, fichiers in os.walk(racine):
        sous[:] = [s for s in sous if s != "__MACOSX" and not s.startswith(".")]
        if "compresser" in fichiers:
            candidats.append(d)
    if not candidats:
        return None, False
    candidats.sort(key=lambda d: d.count(os.sep))
    meilleur = candidats[0]
    rel = os.path.relpath(meilleur, racine).split(os.sep)
    return meilleur, rel[-1] == "code" and len(rel) <= 2


def preparer(rendu, travail, rapport):
    """Extrait le rendu, vérifie sa structure et compile.

    Renvoie le répertoire de code prêt à être testé, ou None.
    """
    extrait = os.path.join(travail, "rendu")
    try:
        extraire(rendu, extrait)
    except Exception as e:                      # archive illisible
        rapport.verifier("structure", "lecture du rendu", False, str(e))
        return None
    code, conforme = trouver_code(extrait)
    if not rapport.verifier("structure", "script `compresser` trouvé", code is not None,
                            "aucun fichier nommé `compresser` dans le rendu"):
        return None
    rapport.verifier("structure", "code placé dans un répertoire `code/` à la racine", conforme,
                     f"trouvé dans {os.path.relpath(code, extrait)}")
    for script in ("compresser", "decompresser"):
        chemin = os.path.join(code, script)
        if not rapport.verifier("structure", f"script `{script}` présent",
                                os.path.isfile(chemin)):
            return None
        executable = os.access(chemin, os.X_OK)
        rapport.verifier("structure", f"script `{script}` exécutable", executable,
                         f"faire : chmod +x {script} (et vérifier que l'archive conserve ce droit)")
        if not executable:                    # on poursuit quand même les vérifications
            os.chmod(chemin, os.stat(chemin).st_mode | stat.S_IXUSR)
        with open(chemin, "rb") as f:
            debut = f.read(256)
        rapport.verifier("structure", f"script `{script}` commence par #!", debut.startswith(b"#!"),
                         "la première ligne doit être par exemple #!/bin/bash")
        rapport.verifier("structure", f"script `{script}` sans fins de ligne Windows",
                         b"\r\n" not in debut, "convertir le fichier (dos2unix)")
    readme = [f for f in os.listdir(code) if f.upper().startswith("README")]
    rapport.verifier("structure", "fichier README présent", bool(readme))
    if any(os.path.exists(os.path.join(code, m)) for m in ("Makefile", "makefile")):
        try:
            r = subprocess.run(["make"], cwd=code, capture_output=True, timeout=DELAI_MAKE)
            ok, msg = r.returncode == 0, r.stderr.decode(errors="replace")[-500:]
        except subprocess.TimeoutExpired:
            ok, msg = False, f"plus de {DELAI_MAKE} s"
        if not rapport.verifier("structure", "compilation (make)", ok, msg):
            return None
    for journal in ("compression.txt", "decompression.txt"):
        p = os.path.join(code, journal)
        if os.path.exists(p):
            os.remove(p)
    return code


# --------------------------------------------------------------------------
# Exécution des commandes et analyse des journaux
# --------------------------------------------------------------------------
def executer(code, args, delai=DELAI_COMMANDE):
    """Lance ./<args> depuis le répertoire de code. Renvoie (code_retour, message)."""
    try:
        r = subprocess.run(["./" + args[0]] + args[1:], cwd=code, capture_output=True,
                           timeout=delai)
        return r.returncode, r.stderr.decode(errors="replace").strip()[-300:]
    except subprocess.TimeoutExpired:
        return None, f"délai de {delai} s dépassé"
    except OSError as e:
        return None, str(e)


def lire_journal(code, nom):
    """Lignes non vides du journal `nom` (dans le répertoire de code)."""
    p = os.path.join(code, nom)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8", errors="replace") as f:
        return [l.rstrip("\r\n") for l in f if l.strip()]


def meme_nom(champ, chemin):
    return champ.strip() in (chemin, os.path.basename(chemin))


def analyser_ligne_compression(ligne, entree, sortie, b, attendu=None):
    """Vérifie une ligne de compression.txt. Renvoie la liste des erreurs.

    `attendu` (testeur seulement) donne nb_codes et taille_dico exacts.
    """
    champs = ligne.split(";")
    if len(champs) != 9:
        return [f"{len(champs)} champs au lieu de 9 : {ligne!r}"]
    champs = [c.strip() for c in champs]
    e = []
    if not meme_nom(champs[0], entree):
        e.append(f"champ 1 (fichier d'entrée) = {champs[0]!r}")
    if not meme_nom(champs[1], sortie):
        e.append(f"champ 2 (fichier de sortie) = {champs[1]!r}")
    for k, nom in ((2, "taille d'entrée"), (3, "taille de sortie"), (6, "b"),
                   (7, "nombre de codes"), (8, "taille du dictionnaire")):
        if not RE_ENTIER.match(champs[k]):
            e.append(f"champ {k + 1} ({nom}) n'est pas un entier : {champs[k]!r}")
    if not RE_TAUX.match(champs[4]):
        e.append(f"champ 5 (taux) doit avoir exactement 5 décimales : {champs[4]!r}")
    if not RE_TEMPS.match(champs[5]):
        e.append(f"champ 6 (temps en ms) n'est pas un nombre : {champs[5]!r}")
    if e:
        return e
    t_in = os.path.getsize(entree)
    t_out = os.path.getsize(sortie) if os.path.exists(sortie) else -1
    if int(champs[2]) != t_in:
        e.append(f"taille d'entrée {champs[2]} au lieu de {t_in}")
    if int(champs[3]) != t_out:
        e.append(f"taille de sortie {champs[3]} au lieu de {t_out}")
    taux = 0.0 if t_in == 0 else t_out / t_in
    if abs(float(champs[4]) - taux) > 1.5e-5:
        e.append(f"taux {champs[4]} au lieu de {taux:.5f}")
    if int(champs[6]) != b:
        e.append(f"b = {champs[6]} au lieu de {b}")
    if attendu:
        if int(champs[7]) != attendu["nb_codes"]:
            e.append(f"nombre de codes {champs[7]} au lieu de {attendu['nb_codes']}")
        if int(champs[8]) != attendu["taille_dico"]:
            e.append(f"taille du dictionnaire {champs[8]} au lieu de {attendu['taille_dico']}")
    return e


def analyser_ligne_decompression(ligne, entree, sortie):
    """Vérifie une ligne de decompression.txt. Renvoie la liste des erreurs."""
    champs = ligne.split(";")
    if len(champs) != 5:
        return [f"{len(champs)} champs au lieu de 5 : {ligne!r}"]
    champs = [c.strip() for c in champs]
    e = []
    if not meme_nom(champs[0], entree):
        e.append(f"champ 1 (fichier d'entrée) = {champs[0]!r}")
    if not meme_nom(champs[1], sortie):
        e.append(f"champ 2 (fichier de sortie) = {champs[1]!r}")
    for k in (2, 3):
        if not RE_ENTIER.match(champs[k]):
            e.append(f"champ {k + 1} n'est pas un entier : {champs[k]!r}")
    if not RE_TEMPS.match(champs[4]):
        e.append(f"champ 5 (temps en ms) n'est pas un nombre : {champs[4]!r}")
    if e:
        return e
    if int(champs[2]) != os.path.getsize(entree):
        e.append(f"taille d'entrée {champs[2]} au lieu de {os.path.getsize(entree)}")
    if os.path.exists(sortie) and int(champs[3]) != os.path.getsize(sortie):
        e.append(f"taille de sortie {champs[3]} au lieu de {os.path.getsize(sortie)}")
    return e


# --------------------------------------------------------------------------
# Vérification du format sur une entrée
# --------------------------------------------------------------------------
def entrees_de_validation():
    """(nom, contenu, b) : entrées sur lesquelles on lance compresser."""
    texte = ("Les methodes de Lempel et Ziv decoupent le texte en phrases. " * 300).encode()
    octets = bytes(range(256)) * 8 + bytes(range(255, -1, -1)) * 8
    return [
        ("vide", b"", None),
        ("un_caractere", b"a", None),
        ("texte", texte, None),
        ("texte_b24", texte, 24),
        ("texte_b9", texte, 9),
        ("octets_b12", octets, 12),
        ("accents_utf8", "Fichier é à ç œ — 日本 😀 ".encode("utf-8") * 50, 16),
    ]


def coherence(contenu, taille_sortie, b, nb_codes, taille_dico):
    """Contraintes que vérifie tout fichier compressé correct."""
    e = []
    n = len(contenu)
    if n == 0 and nb_codes != 0:
        e.append("un fichier vide doit donner 0 code")
    if n > 0 and not 1 <= nb_codes <= n:
        e.append(f"nombre de codes {nb_codes} hors de [1, {n}]")
    if not 256 <= taille_dico <= min(1 << b, 256 + max(nb_codes - 1, 0)):
        e.append(f"taille du dictionnaire {taille_dico} impossible ({nb_codes} codes, b = {b})")
    # chaque code occupe entre 8 et b bits ; plus l'octet d'en-tête et le bourrage
    mini, maxi = 1 + (8 * nb_codes + 7) // 8, 1 + (b * nb_codes + 7) // 8
    if not mini <= taille_sortie <= maxi:
        e.append(f"taille du fichier compressé {taille_sortie} incompatible avec "
                 f"{nb_codes} codes de 8 à {b} bits (attendu entre {mini} et {maxi} octets)")
    return e


def verifier_entree(code, nom, contenu, b_arg, travail, rapport):
    b = b_arg if b_arg is not None else B_DEFAUT
    entree = os.path.join(travail, nom + ".txt")
    sortie = os.path.join(travail, nom + ".lzmw")
    retour = os.path.join(travail, nom + ".dec")
    with open(entree, "wb") as f:
        f.write(contenu)
    nom_b = f"{nom} (b = {b}{'' if b_arg is not None else ', par défaut'})"

    avant = len(lire_journal(code, "compression.txt"))
    args = ["compresser", entree, sortie] + ([str(b_arg)] if b_arg is not None else [])
    ret, err = executer(code, args)
    if not rapport.verifier("execution", f"{nom_b} : compresser se termine sans erreur",
                            ret == 0 and os.path.exists(sortie), f"code de retour {ret} {err}"):
        return
    with open(sortie, "rb") as f:
        produit = f.read()
    rapport.verifier("format", f"{nom_b} : le fichier compressé commence par l'octet b",
                     len(produit) >= 1 and produit[0] == b,
                     f"premier octet = {produit[0] if produit else 'aucun'}, attendu {b}")
    lignes = lire_journal(code, "compression.txt")
    if not rapport.verifier("journaux", f"{nom_b} : une ligne ajoutée à compression.txt",
                            len(lignes) == avant + 1, f"{len(lignes) - avant} ligne(s) ajoutée(s)"):
        return
    e = analyser_ligne_compression(lignes[-1], entree, sortie, b)
    if rapport.verifier("journaux", f"{nom_b} : ligne de compression.txt bien formée", not e,
                        " ; ".join(e)):
        champs = [c.strip() for c in lignes[-1].split(";")]
        e = coherence(contenu, len(produit), b, int(champs[7]), int(champs[8]))
        rapport.verifier("format", f"{nom_b} : taille du fichier cohérente avec le journal",
                         not e, " ; ".join(e))

    avant = len(lire_journal(code, "decompression.txt"))
    ret, err = executer(code, ["decompresser", sortie, retour])
    if not rapport.verifier("execution", f"{nom_b} : decompresser se termine sans erreur",
                            ret == 0 and os.path.exists(retour), f"code de retour {ret} {err}"):
        return
    lignes = lire_journal(code, "decompression.txt")
    if rapport.verifier("journaux", f"{nom_b} : une ligne ajoutée à decompression.txt",
                        len(lignes) == avant + 1, f"{len(lignes) - avant} ligne(s) ajoutée(s)"):
        e = analyser_ligne_decompression(lignes[-1], sortie, retour)
        rapport.verifier("journaux", f"{nom_b} : ligne de decompression.txt bien formée", not e,
                         " ; ".join(e))


def tester_usage(code, rapport):
    """Un appel incorrect doit échouer (code de retour non nul)."""
    ret, _ = executer(code, ["compresser"], 30)
    rapport.verifier("usage", "compresser sans argument renvoie un code d'erreur",
                     ret not in (0, None))
    ret, _ = executer(code, ["decompresser"], 30)
    rapport.verifier("usage", "decompresser sans argument renvoie un code d'erreur",
                     ret not in (0, None))


def valider(rendu, rapport, verifications_supplementaires=None):
    """Point d'entrée commun au validateur et au testeur.

    `verifications_supplementaires(code, travail, rapport)` est appelée (par le
    testeur) une fois les vérifications de format faites.
    """
    with tempfile.TemporaryDirectory(prefix="lzmw_") as travail:
        rapport.info("== Structure du rendu")
        code = preparer(rendu, travail, rapport)
        if code is None:
            return rapport
        sorties = os.path.join(travail, "sorties")
        os.makedirs(sorties)
        rapport.info("== Format des fichiers et des journaux")
        for nom, contenu, b in entrees_de_validation():
            verifier_entree(code, nom, contenu, b, sorties, rapport)
        rapport.info("== Usage")
        tester_usage(code, rapport)
        if verifications_supplementaires:
            verifications_supplementaires(code, sorties, rapport)
    return rapport


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    if sys.version_info < (3, 8):
        print("Python 3.8 ou plus récent est nécessaire.")
        return 2
    rapport = valider(os.path.abspath(argv[1]), Rapport())
    ok, total = rapport.bilan()
    print(f"\nBilan : {ok}/{total} vérifications réussies.")
    if ok == total:
        print("Votre rendu est analysable par le testeur automatique.")
        print("(Cela ne garantit pas que votre compression est correcte.)")
        return 0
    print("Corrigez les points en ÉCHEC avant de déposer votre rendu.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
