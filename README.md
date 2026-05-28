![Python](https://img.shields.io/badge/Python-3.x-blue)
![PySide6](https://img.shields.io/badge/PySide6-Qt%20for%20Python-green)
![QML](https://img.shields.io/badge/QML-Qt%20Quick-41CD52)
![Blender](https://img.shields.io/badge/Blender-3D-orange)
![Figma](https://img.shields.io/badge/Figma-UI%20Design-purple)

![Photoshop](https://img.shields.io/badge/Photoshop-Image%20Editing-31A8FF)
![Logo du projet](dev/app/assets/logo.png)

## Résumé

**Le Coup Parfait** est un jeu de billard réaliste en 3D développé avec Python et PySide6. Le projet combine une interface graphique, une logique de jeu, une simulation physique et une section réseau permettant d'interagir avec certains éléments de l'application.

Le point d'entrée principal de l'application se trouve dans [`dev/app/main.py`](dev/app/main.py).

## Structure utile

- Application principale : [`dev/app/main.py`](dev/app/main.py)
- Serveur réseau : [`dev/app/network/server.py`](dev/app/network/server.py)
- Ressources Qt : [`dev/app/resource/resource_rc.qrc`](dev/app/resource/resource_rc.qrc)
- Ressources compilées : [`dev/app/resource/compiled_resource_rc.py`](dev/app/resource/compiled_resource_rc.py)
- Table de billard QML : [`dev/app/qt-quick/PoolTable.qml`](dev/app/qt-quick/PoolTable.qml)
- Modèle 3D GLB : [`dev/app/qt-quick/pool_table.glb`](dev/app/qt-quick/pool_table.glb)

## Compilation des images

Les images et ressources Qt sont regroupées dans le fichier [`resource_rc.qrc`](dev/app/resource/resource_rc.qrc). Pour générer le fichier Python utilisé par l'application, exécuter la commande suivante depuis la racine du projet :

```bash
pyside6-rcc ./dev/app/resource/resource_rc.qrc -o ./dev/app/resource/compiled_resource_rc.py
```

La cible `resources` du [`Makefile`](Makefile) utilise cette même commande.

## Contributions assistées par IA

Certaines parties du projet ont été réalisées ou assistées avec des outils d'intelligence artificielle :

- Le CSS de l'interface tablette a été réalisé avec **Chat GPT 5.5**. Le style de la poignée du widget de tir, aussi appelée _shooting widget_, a toutefois été réalisé manuellement, puisque l'IA n'arrivait pas à déterminer correctement son emplacement dans l'interface.
- Dans [`dev/app/network/server.py`](dev/app/network/server.py), la classe `ControllerRequestHandler` a été réalisée avec l'aide de l'IA.
- L'IA a également servi à produire un cours accéléré _(crash course)_ sur QML afin de faciliter l'intégration de cette technologie dans le projet.
- Le fichier [`PoolTable.qml`](dev/app/qt-quick/PoolTable.qml) a été généré avec `pyside6-balsamui`.
- Le fichier Blender exporté en GLB est situé dans le dossier [`dev/app/qt-quick`](dev/app/qt-quick), plus précisément ici : [`dev/app/qt-quick/pool_table.glb`](dev/app/qt-quick/pool_table.glb).
- Assistance pour l'évolution de la logique des collisions (coefficient de restitution).
- Ajustement autonome des documents de conception.


## Logiciels utilisés

- **Figma** a été utilisé pour organiser et concevoir l'interface utilisateur : [WMMH Le coup parfait](https://www.figma.com/design/f1Q2mBmKFwUQy9xyFu7q73/WMMH--Le-coup-parfait?node-id=0-1&t=CCWEKe8HT9RUUBrN-1).
- **Blender** a été utilisé pour la partie 3D, notamment les textures, les transformations et la scène.
- **Adobe Photoshop** a été utilisé pour modifier et préparer certaines images du projet.
- **Trello** a été utilisé pour la gestion des tâches et le suivi du projet : [WMMH Le coup parfait](https://trello.com/invite/b/69c9baf269dfb1d5167d98af/ATTIf4250a7e65192601f306c1fb8f320f482E4E728C/wmmh-le-coup-parfait).

## Licence

Les images situées dans [`dev/app/assets`](dev/app/assets) et [`dev/app/network/assets`](dev/app/network/assets) sont utilisées comme ressources visuelles du projet. Certaines d'entre elles ont été générées avec **Chat GPT 5.5**. Selon les [conditions d'utilisation d'OpenAI](https://openai.com/policies/terms-of-use/), l'utilisateur conserve ses droits sur les entrées fournies et détient les droits sur les sorties générées, dans la mesure permise par la loi applicable. Leur utilisation dans ce projet demeure sous la responsabilité de l'équipe, notamment pour le respect des droits de tiers et des politiques applicables.

Le modèle de table de billard utilisé dans la scène Qt Quick, incluant [`dev/app/qt-quick/pool_table.glb`](dev/app/qt-quick/pool_table.glb), est soumis à sa licence propre. Celle-ci est disponible dans [`docs/LICENSE/pool_table_license.pdf`](docs/LICENSE/pool_table_license.pdf).

## Bogues persistents / Fonctionnalités non implémentées
- **Affichage des heatmap** : Lorsqu'une partie est sauvegardée et chargée ou que l'on crée une nouvelle partie après en avoir déjà créé une, le heatmap ne s'affiche plus.
- **Mise à jour des profils** : À la fin d'une partie, la mise, le nombre de victoires et de défaites des profils joueurs ne sont pas mis à jour.
- **Menu de réglages** : Le menu des réglages dans le menu principal n'est pas implémenté.

## Membres de l'équipe

| Nom, Prénom      | Adresse courriel            | Responsabilité attitrée |
| ---------------- | --------------------------- | ----------------------- |
| Alawieh, Hussein | husseinlego@gmail.com       | Mathématique            |
| Godard, Mickael  | mickgodard@gmail.com        | Physique                |
| Kenichi, Wassim  | wassimkenichi@gmail.com     | Informatique            |
| Maazoun, Mohamed | mohamed_maazoun@hotmail.com | Gestion                 |
