
from chemistry_engine import analyze_molecule
from pprint import pprint
import traceback

print("=" * 60)
print("DIAGNOSTIC DU CHEMISTRY ENGINE - P1")
print("=" * 60)

smiles = "CCO"

try:
    print("\nAnalyse de la molécule :", smiles)

    result = analyze_molecule(smiles)

    print("\n1. TYPE DU RESULTAT")
    print(type(result))

    print("\n2. CLES DISPONIBLES")

    if isinstance(result, dict):
        print(list(result.keys()))
    else:
        print("Le résultat n'est pas un dictionnaire.")

    print("\n3. RESULTAT COMPLET")
    pprint(result, sort_dicts=False)

    print("\n4. VERIFICATION DU STATUT")

    if isinstance(result, dict):
        print("Status :", result.get("status"))
        print("Erreur :", result.get("error"))

    print("\n5. VERIFICATION DES MODULES")

    if isinstance(result, dict):
        for key in [
            "molecule",
            "retrosynthesis",
            "evaluation",
            "reaction_tree"
        ]:
            print(f"{key} :", "Présent" if key in result else "Absent")

except Exception:
    print("\nUNE EXCEPTION EST SURVENUE :")
    traceback.print_exc()
