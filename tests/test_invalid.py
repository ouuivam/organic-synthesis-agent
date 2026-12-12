
from chemistry_engine.molecule_parser import parse_molecule

try:
    result = parse_molecule("INVALID")
    print(result)

except ValueError as error:
    print("Erreur détectée correctement :", error)
