

\# Contrat d'intégration – Chemistry Engine



\## 1. Rôle du module



Le module `chemistry\_engine` fournit les fonctionnalités d'analyse moléculaire et de planification rétrosynthétique.



Il reçoit une molécule cible sous forme de SMILES et retourne :



\- Ses propriétés moléculaires.

\- Les routes rétrosynthétiques proposées.

\- L'évaluation des routes.

\- L'arbre de réactions.



Le moteur constitue une aide à la recherche informatique. Les résultats doivent être examinés et validés par des spécialistes.



\## 2. Point d'entrée principal



Personne 2 doit utiliser la fonction :



```python

from chemistry\_engine import analyze\_molecule



result = analyze\_molecule("CCO")

```



Paramètre :



\- `smiles` : chaîne de caractères contenant le SMILES de la molécule cible.



La fonction retourne un dictionnaire Python exploitable par les autres composants du système.



\## 3. Structure générale du résultat



Le résultat contient cinq blocs principaux :



```text

result

├── status

├── molecule

├── retrosynthesis

├── evaluation

└── reaction\_tree

```



\### 3.1. Bloc status



Indique si l'analyse complète a réussi.



Valeurs possibles :



\- `success` : analyse terminée correctement.

\- `error` : une erreur est survenue.



\### 3.2. Bloc molecule



Informations retournées :



| Champ | Description |

|---|---|

| input\_smiles | SMILES fourni par l'utilisateur |

| canonical\_smiles | SMILES canonique |

| formula | Formule moléculaire |

| molecular\_weight | Masse moléculaire |

| number\_of\_atoms | Nombre d'atomes |

| number\_of\_bonds | Nombre de liaisons |

| logP | Coefficient de partage calculé |

| tpsa | Surface polaire topologique |



\### 3.3. Bloc retrosynthesis



Contient :



\- `is\_solved` : indique si une solution rétrosynthétique a été trouvée.

\- `statistics` : statistiques de recherche.

\- `routes` : routes rétrosynthétiques sous forme de structures imbriquées.

\- `output\_file` : chemin du fichier JSON généré.

\- `config\_file` : chemin du fichier de configuration utilisé.

\- `run\_id` : identifiant unique de l'exécution.



Statistiques disponibles :



| Champ | Description |

|---|---|

| is\_solved | Recherche résolue ou non |

| number\_of\_routes | Nombre de routes indiqué par les statistiques AiZynthFinder |

| number\_of\_solved\_routes | Nombre de routes résolues |

| number\_of\_steps | Nombre d'étapes |

| search\_time | Temps de recherche |

| top\_score | Meilleur score du modèle |



Chaque route contient des molécules et des réactions organisées hiérarchiquement avec leurs éventuels enfants, scores et métadonnées.



\### 3.4. Bloc evaluation



Contient les informations suivantes :



\- `status`

\- `target\_smiles`

\- `completeness`

\- `steps`

\- `availability`

\- `structural\_validity`

\- `model\_evaluation`

\- `statistics`

\- `data\_quality`



\*\*completeness\*\*



\- `is\_solved`

\- `number\_of\_solved\_routes`

\- `evaluation`



\*\*steps\*\*



\- `number\_of\_steps`

\- `evaluation`



\*\*availability\*\*



\- `total\_terminal\_molecules`

\- `available\_in\_stock`

\- `not\_available\_in\_stock`

\- `unknown\_stock\_status`

\- `distinct\_available\_smiles`

\- `evaluation`



\*\*structural\_validity\*\*



\- `valid\_molecules`

\- `invalid\_molecules`

\- `is\_valid`



\*\*model\_evaluation\*\*



\- `top\_score`

\- `description`



\*\*statistics\*\*



\- `number\_of\_routes`

\- `number\_of\_molecules`

\- `number\_of\_reactions`

\- `number\_of\_terminal\_molecules`



\*\*data\_quality\*\*



\- `is\_valid`

\- `number\_of\_warnings`

\- `warnings`



\### 3.5. Bloc reaction\_tree



Contient :



\- `status`

\- `target\_smiles`

\- `roots`

\- `nodes`

\- `edges`

\- `leaves`

\- `available\_leaves`

\- `unavailable\_leaves`

\- `unknown\_leaves`

\- `statistics`

\- `data\_quality`



Un nœud peut représenter :



\- Une molécule (`type = mol`).

\- Une réaction (`type = reaction`).



Les molécules peuvent contenir leur SMILES, leur disponibilité en stock et leurs scores.



Les réactions peuvent contenir leurs métadonnées.



Les arêtes définissent les relations entre les nœuds avec `source` et `target`.



Les feuilles représentent les molécules terminales des routes. Elles sont classées selon leur statut de disponibilité dans la base de stock.



\*\*statistics\*\* contient notamment :



\- `number\_of\_routes`

\- `number\_of\_nodes`

\- `number\_of\_molecules`

\- `number\_of\_reactions`

\- `number\_of\_leaves`

\- `number\_of\_available\_leaves`

\- `number\_of\_unavailable\_leaves`

\- `number\_of\_unknown\_stock\_leaves`



\*\*data\_quality\*\* contient :



\- `number\_of\_warnings`

\- `warnings`



\## 4. Exemple réel : éthanol



SMILES cible : `CCO`



Résultats observés lors d'un test :



\- Statut général : success.

\- Routes trouvées selon les statistiques AiZynthFinder : 11.

\- Routes résolues : 8.

\- Étapes : 1.

\- Routes représentées dans l'arbre JSON : 5.

\- Nœuds : 15.

\- Molécules : 10.

\- Réactions : 5.

\- Molécules terminales en stock : 5 sur 5.

\- Validité structurelle : 10 molécules valides sur 10.



Remarque : les 11 routes correspondent aux statistiques de recherche d'AiZynthFinder, tandis que les 5 routes correspondent aux arbres effectivement présents dans le fichier JSON exploité par le moteur.



Ces valeurs sont des résultats de test et peuvent varier selon la recherche.



\## 5. Gestion des erreurs



Lorsque le SMILES est invalide ou qu'une étape du pipeline échoue, la fonction retourne un statut `error`.



Personne 2 doit vérifier le statut avant d'exploiter les autres blocs :



```python

result = analyze\_molecule(smiles)



if result\["status"] == "success":

&#x20;   molecule = result\["molecule"]

&#x20;   retrosynthesis = result\["retrosynthesis"]

&#x20;   evaluation = result\["evaluation"]

&#x20;   tree = result\["reaction\_tree"]

else:

&#x20;   print(result.get("error"))

```



\## 6. Recommandations pour l'intégration multi-agents



\- L'agent coordinateur appelle `analyze\_molecule(smiles)`.

\- L'agent d'analyse moléculaire exploite le bloc `molecule`.

\- L'agent de planification exploite `retrosynthesis`.

\- L'agent d'évaluation exploite `evaluation`.

\- L'agent de visualisation exploite `reaction\_tree`.



Les agents doivent conserver les SMILES et les identifiants des nœuds pour relier correctement les informations.



\## 7. Précautions d'interprétation



\- Un score de modèle n'est pas une probabilité de réussite expérimentale.

\- Une route résolue par AiZynthFinder n'est pas une validation expérimentale.

\- La présence d'un précurseur dans ZINC ne garantit pas sa disponibilité commerciale réelle.

\- Le statut `in\_stock` dépend de la base de stock locale utilisée par AiZynthFinder.

\- Les propositions doivent être validées par des spécialistes.



\## 8. Environnement technique



Le moteur utilise deux environnements Conda :



\- `organic\_synthesis` : RDKit et Pytest.

\- `aizynth\_env` : AiZynthFinder.



La variable `AIZYNTH\_EXE` doit pointer vers l'exécutable `aizynthcli.exe`.



Le moteur génère automatiquement un fichier de configuration propre à chaque exécution :



`results/aizynth\_config\_<run\_id>.yml`



Les résultats JSON sont enregistrés dans :



`results/retrosynthesis\_result\_<run\_id>.json`



Chaque exécution possède un identifiant unique afin de distinguer ses fichiers de configuration et ses résultats.



