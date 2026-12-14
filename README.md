# Inspection visuelle des surfaces d’avions

Projet de vision par ordinateur utilisant un modèle YOLO pour repérer des défauts potentiels sur des images de surfaces d’avions et générer un rapport PDF.

## Fonctionnement

1. Charger une image dans l’interface Gradio.
2. Ajuster le seuil de confiance entre 0,10 et 0,90 (0,25 par défaut).
3. Lancer l’analyse : le modèle effectue l’inférence sur CPU avec une taille d’analyse de 1024 pixels.
4. Consulter l’image annotée, les classes prédites et les scores.
5. Télécharger le rapport PDF avec les images, la synthèse et les coordonnées des détections.

Les catégories prévues dans le rapport sont : fissure, bosse / enfoncement, tête de fixation manquante, peinture écaillée et rayure. Les classes effectivement prédites dépendent du modèle fourni.

## Installation sous Windows

Installer Python dans un environnement compatible avec PyTorch et Ultralytics, puis exécuter dans le dossier du projet :

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

L’interface s’ouvre dans le navigateur. Le serveur écoute uniquement sur `127.0.0.1`, sans lien public Gradio. Le port utilisé est affiché dans le terminal (généralement 7860).

## Contenu

| Fichier | Description |
| --- | --- |
| `app.py` | Interface Gradio et inférence YOLO |
| `rapport.py` | Génération du rapport PDF |
| `best.pt` | Poids du modèle fourni avec le projet (~22,5 Mo) |
| `requirements.txt` | Dépendances Python |

Les rapports sont créés dans `rapports/`. Les environnements virtuels, caches, images soumises et rapports locaux ne sont pas versionnés.

## Limites

Ce projet est un prototype pédagogique. Les prédictions nécessitent une vérification humaine ; une absence de détection ne garantit pas l’absence de défaut. Les scores de confiance ne sont pas des probabilités certifiées.

Le logiciel ne détermine ni la gravité d’un défaut, ni ses dimensions physiques, ni une réparation, ni l’aptitude au vol. Le jeu de données d’entraînement et le protocole d’évaluation ne sont pas inclus dans ce dépôt. Les métriques mentionnées dans le générateur de rapport ne sont pas revalidées par cette publication.
