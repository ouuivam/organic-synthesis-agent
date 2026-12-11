# Organic Synthesis AI – Intelligent Organic Retrosynthesis

## 1. Présentation du projet

**Organic Synthesis AI** est une application web intelligente d'aide à la conception de voies de synthèse organique, développée avec Django et une architecture multi-agents basée sur LangGraph.

L'utilisateur fournit une molécule cible sous forme de SMILES (*Simplified Molecular Input Line Entry System*). Le système analyse sa structure, recherche des voies rétrosynthétiques candidates, évalue les résultats et génère une visualisation de l'arbre de réactions ainsi qu'un rapport détaillé.

L'application combine un moteur chimique spécialisé et plusieurs agents intelligents utilisant Gemini pour interpréter et présenter les résultats.

<img width="1895" height="906" alt="image" src="https://github.com/user-attachments/assets/233e3c34-9ca0-49c9-9500-18318dd73d9c" />
<img width="1897" height="910" alt="image" src="https://github.com/user-attachments/assets/8f769e1b-8351-48d4-8969-0d54827930ff" />
<img width="1902" height="907" alt="image" src="https://github.com/user-attachments/assets/07c067f7-700c-4aad-8015-d1363ecdf1a1" />


### Objectifs principaux

- Analyser et caractériser les molécules à partir de leurs SMILES.
- Générer des voies rétrosynthétiques candidates.
- Évaluer la complétude et la validité structurelle des routes.
- Examiner la disponibilité des précurseurs dans la base de stock.
- Construire et visualiser un arbre de réactions.
- Générer automatiquement un rapport d'analyse.
- Proposer une interface web permettant de suivre les différentes étapes du workflow.

**Important :** les résultats sont des prédictions computationnelles. Ils ne constituent pas une validation expérimentale des réactions proposées.

---

## 2. Architecture du système

Le projet repose sur une architecture modulaire combinant un moteur chimique, un système multi-agents et une interface web.

### 2.1. Moteur chimique

Le moteur chimique constitue le cœur analytique du système.

Il utilise :

- **RDKit** : validation et analyse des structures moléculaires.
- **AiZynthFinder** : recherche de voies rétrosynthétiques.
- **Modèles USPTO** : prédiction de transformations chimiques.
- **ZINC Stock** : évaluation de la disponibilité des précurseurs dans les données de stock.

Ses principales responsabilités sont :

- Validation et canonicalisation des SMILES.
- Extraction des propriétés moléculaires.
- Recherche des routes rétrosynthétiques.
- Évaluation des routes candidates.
- Vérification structurelle des molécules.
- Construction de l'arbre de réactions.
- Fourniture de résultats structurés aux agents.

### 2.2. Système multi-agents

L'orchestration est assurée par **LangGraph**. Chaque agent intervient dans une étape spécifique du workflow.

| Agent | Responsabilité |
|---|---|
| Coordinateur | Lance le pipeline chimique et centralise les résultats. |
| Agent moléculaire | Interprète les propriétés et descripteurs de la molécule cible. |
| Agent de planification | Analyse les voies rétrosynthétiques retournées par AiZynthFinder. |
| Agent d'évaluation | Interprète la complétude, la disponibilité et la validité structurelle. |
| Agent de visualisation | Construit l'arbre de réactions et génère sa représentation graphique. |
| Agent de rapport | Assemble les résultats dans un rapport final. |
| Agent d'erreur | Produit un rapport explicatif lorsqu'une analyse échoue. |

Les agents utilisent **Gemini**, intégré avec `langchain-google-genai`, pour interpréter et présenter les données.

Si Gemini est indisponible, le système prévoit un mécanisme de repli sur les informations calculées par le moteur, lorsque cela est possible.

### 2.3. Interface web

L'application web est développée avec **Django**.

Elle permet de :

- Saisir une molécule cible sous forme de SMILES.
- Lancer une analyse.
- Suivre la progression des agents.
- Consulter les propriétés moléculaires.
- Explorer les résultats de l'évaluation.
- Visualiser les arbres de réactions.
- Consulter l'historique des analyses.
- Télécharger les rapports Markdown et les arbres de réactions au format PNG.

Les tâches sont exécutées en arrière-plan et leurs états sont sauvegardés au format JSON.

---

## 3. Technologies utilisées

| Domaine | Technologies |
|---|---|
| Langage | Python 3.10 |
| Framework web | Django 5.2 |
| Intelligence artificielle | Gemini |
| Orchestration multi-agents | LangGraph |
| Intégration LLM | LangChain Google GenAI |
| Chimie computationnelle | RDKit |
| Rétrosynthèse | AiZynthFinder 4.4.1 |
| Graphes | NetworkX |
| Visualisation | Matplotlib, Plotly |
| Rapports | Markdown |
| Configuration | python-dotenv |
| Stockage des résultats | JSON |
| Tests | Pytest |
| Modèles chimiques | ONNX |
| Base de précurseurs | ZINC Stock |

---

## 4. Structure du projet

```text
organic-synthesis-agent-v3-django/
│
├── chemistry_engine/
│   ├── __init__.py
│   ├── molecule_parser.py
│   ├── retrosynthesis.py
│   ├── evaluator.py
│   ├── reaction_tree.py
│   ├── pipeline.py
│   └── paths.py
│
├── multi_agent_system/
│   ├── __init__.py
│   ├── agents.py
│   ├── graph.py
│   ├── state.py
│   ├── llm.py
│   └── history.py
│
├── web/
│   ├── views.py
│   ├── urls.py
│   ├── jobs.py
│   ├── plots.py
│   ├── context.py
│   └── templates/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── aizynth_data/          # Données locales, non incluses dans Git
│
├── results/               # Résultats générés, non versionnés
│   ├── jobs/
│   └── history/
│
├── tests/
│
├── documentation/
│   └── INTEGRATION.md
│
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

Les répertoires `aizynth_data/` et `results/` ne sont pas destinés à être versionnés dans le dépôt Git.

---

## 5. Prérequis

Avant de commencer, installer :

- Python 3.10.
- Conda ou Miniconda (recommandé pour gérer l'environnement Python).
- Git.
- Un accès à une clé API Google Gemini.
- Les données publiques nécessaires à AiZynthFinder.

**Remarque :** l'installation des dépendances Python ne suffit pas à elle seule. Les modèles ONNX, les fichiers de templates et la base de stock AiZynthFinder doivent également être disponibles localement.

---

## 6. Installation du projet

### Étape 1 – Cloner le dépôt

```bash
git clone <URL_DU_DEPOT_GITHUB>
```

Accéder au répertoire :

```bash
cd organic-synthesis-agent-v3-django
```

### Étape 2 – Créer un environnement Python

Avec Conda :

```bash
conda create -n organic_synthesis python=3.10 -y
```

Activer l'environnement :

```bash
conda activate organic_synthesis
```

### Étape 3 – Installer les dépendances

```bash
python -m pip install --upgrade pip
```

```bash
python -m pip install -r requirements.txt
```

Vérifier les dépendances :

```bash
python -m pip check
```

**Remarque :** l'installation doit être validée sur l'environnement et le système d'exploitation utilisés. Certaines dépendances scientifiques, notamment RDKit et AiZynthFinder, peuvent nécessiter une procédure d'installation spécifique selon la plateforme.

---

## 7. Configuration des variables d'environnement

Le projet utilise un fichier `.env` pour gérer les paramètres sensibles et les configurations locales.

### Étape 1 – Créer le fichier `.env`

Copier le fichier d'exemple :

Sous Windows PowerShell :

```powershell
Copy-Item .env.example .env
```

### Étape 2 – Configurer Gemini

Ouvrir le fichier `.env` et renseigner sa propre clé API :

```env
GOOGLE_API_KEY=VOTRE_CLE_API_GEMINI
```

La clé API peut être obtenue depuis Google AI Studio :

https://aistudio.google.com/

### Étape 3 – Configurer Django

Exemple de configuration locale :

```env
DJANGO_SECRET_KEY=une-cle-secrete-personnelle
DJANGO_DEBUG=1
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

### Étape 4 – Configurer AiZynthFinder

```env
AIZYNTH_EXE=
```

Laisser cette variable vide si `aizynthcli` est automatiquement détectable depuis l'environnement Python actif.

Sinon, renseigner le chemin complet vers l'exécutable AiZynthFinder.

Exemple Windows :

```env
AIZYNTH_EXE=C:\chemin\vers\env\Scripts\aizynthcli.exe
```

Ne jamais publier le fichier `.env` ou une clé API dans le dépôt GitHub.

---

## 8. Configuration des données AiZynthFinder

AiZynthFinder nécessite des fichiers de modèles et de données pour effectuer les recherches rétrosynthétiques.

Le répertoire local `aizynth_data/` doit contenir les six fichiers suivants :

```text
aizynth_data/
│
├── uspto_model.onnx
├── uspto_templates.csv.gz
├── uspto_ringbreaker_model.onnx
├── uspto_ringbreaker_templates.csv.gz
├── uspto_filter_model.onnx
└── zinc_stock.hdf5
```

Ces fichiers ne sont pas inclus dans le dépôt Git en raison de leur taille.

Chaque utilisateur doit obtenir les ressources nécessaires à partir des sources officielles ou d'un espace de partage autorisé.

Documentation AiZynthFinder :

https://github.com/MolecularAI/aizynthfinder

**Attention :** vérifier les conditions de licence et de redistribution des modèles et des données avant de les héberger ou de les partager avec d'autres utilisateurs.

Une fois les fichiers installés, le projet vérifie leur présence et génère automatiquement un fichier de configuration AiZynthFinder adapté à chaque exécution dans `results/`.

---

## 9. Lancement de l'application Django

Depuis la racine du projet, avec l'environnement Python activé :

### Vérifier la configuration Django

```bash
python manage.py check
```

### Lancer le serveur local

```bash
python manage.py runserver
```

Ouvrir ensuite le navigateur :

http://127.0.0.1:8000/

L'application est alors accessible depuis le navigateur local.

---

## 10. Exemple d'utilisation

### Exemple : analyse de l'éthanol

SMILES :

```text
CCO
```

Le système effectue les opérations suivantes :

1. Validation du SMILES avec RDKit.
2. Extraction des propriétés moléculaires.
3. Recherche rétrosynthétique avec AiZynthFinder.
4. Interprétation des résultats par les agents Gemini.
5. Évaluation des routes candidates.
6. Construction de l'arbre de réactions.
7. Génération du rapport final.

Les informations disponibles comprennent notamment :

- Formule moléculaire.
- Masse moléculaire.
- Nombre d'atomes et de liaisons.
- LogP et TPSA.
- Nombre de routes retournées par AiZynthFinder.
- Nombre de routes résolues.
- Nombre d'étapes.
- Disponibilité des précurseurs dans les données de stock.
- Validité structurelle.
- Arbre de réactions.
- Rapport final.

### Exemple d'appel direct du moteur chimique

```python
from chemistry_engine import analyze_molecule

result = analyze_molecule("CCO")

print(result)
```

### Exemple d'exécution du graphe multi-agents

```python
from multi_agent_system.graph import run

result = run("CCO")

print(result["final_report"])
```

---

## 11. Tests

Les tests automatisés sont organisés dans le répertoire `tests/`.

Pour les exécuter :

```bash
python -m pytest tests -v
```

Pour vérifier également les tests Python présents à la racine :

```bash
python -m pytest -v
```

Les tests couvrent notamment la validation moléculaire, le traitement des entrées et les composants du système.

Des tests d'intégration doivent également être réalisés avec les données AiZynthFinder et une clé Gemini configurée.

---

## 12. Gestion des résultats

Les résultats sont stockés localement dans le répertoire `results/`.

```text
results/
│
├── jobs/
│   └── fichiers JSON des tâches
│
├── history/
│   └── historique des analyses
│
├── reaction_tree_*.png
│
├── retrosynthesis_result_*.json
│
└── aizynth_config_*.yml
```

Les fichiers sont générés automatiquement pendant l'exécution.

L'historique permet de retrouver les analyses précédentes et de consulter les rapports associés.

Ces données restent locales à l'installation et ne sont pas automatiquement synchronisées entre les différents collaborateurs.

---

## 13. Limites et précautions scientifiques

- Les résultats dépendent des modèles, des templates et des données disponibles.
- Une présence dans la base ZINC ne garantit pas une disponibilité commerciale réelle.
- Un score de modèle ne représente pas une probabilité de réussite expérimentale.
- Une route rétrosynthétique résolue par AiZynthFinder ne constitue pas une validation expérimentale.
- Les propositions doivent être examinées et validées par des chimistes qualifiés.
- La qualité des résultats dépend de la qualité et de la couverture des données utilisées.

---

## 14. Contribution et collaboration

Le projet est conçu pour être partagé et développé de manière collaborative.

Pour contribuer :

1. Cloner le dépôt GitHub.
2. Créer un environnement Python indépendant.
3. Installer les dépendances.
4. Configurer son fichier `.env`.
5. Installer les données AiZynthFinder nécessaires.
6. Vérifier le fonctionnement de l'application.
7. Créer une branche pour les modifications.
8. Soumettre les changements via une Pull Request.

Les fichiers de configuration locaux, les clés API, les environnements virtuels et les résultats générés ne doivent pas être ajoutés au dépôt.

---

## 15. Avertissement

**Organic Synthesis AI est un outil d'aide à l'analyse et à la planification rétrosynthétique.**

Il ne remplace pas l'expertise d'un chimiste, la validation scientifique des transformations proposées ni les essais expérimentaux.

Toute utilisation des routes proposées doit faire l'objet d'une évaluation scientifique et expérimentale appropriée.
