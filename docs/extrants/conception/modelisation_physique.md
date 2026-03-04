# Document I : Fondements Scientifiques - Le Coup Parfait

## 1. Introduction : L'univers du billard en équations

Le billard est souvent approximer pour avoir une vitesse de jeux agréable. Le projet **Le Coup Parfait** ne se contente pas de produire un jeux ; il simule la vie d'une bille qui glisse, tourne, entre en collision et peut-être même saute.

L'objectif de ce document est de détailler comment nous traduisons les lois de la physique en Python, en passant par la gestion du mouvement en 3D et la complexité microscopique des chocs.

---

## 2. Hypothèses de Travail :

Pour qu'un ordinateur puisse calculer 60 images par seconde, nous devons faire des choix. Voici nos compromis :

* **Isotropie du tapis :** Nous considérons que le tapis a la même résistance partout. En réalité, l'usure crée des zones plus rapides, mais nous privilégions ici la prédictibilité du tir pro.
* **Négligence de l'air :** À la vitesse d'une bille ($< 36 \text{ km/h}$), l'air n'offre presque aucune résistance. Nous l'ignorons pour libérer de la puissance de calcul.
* **Modèle de déformation plastique :** Contrairement aux modèles basiques qui disent "la bille rebondit", nous intégrons une analyse de la perte d'énergie interne lors du choc (voir section 4.3).

---

## 3. Le Mouvement de la Bille (Mécanique de Newton-Euler)

### 3.1. Constat

Une bille de billard ne fait pas que se déplacer ($translation$), elle pivote sur elle-même ($rotation$).

* **La Translation :** C'est le centre de la bille qui avance. Elle est régie par la deuxième loi de Newton : $F = m \cdot a$.
* **La Rotation :** C'est l'effet (le "spin"). Elle est régie par le moment d'inertie $I$. Pour une sphère, $I = \frac{2}{5} m R^2$.

### 3.2. Le Glissement :

La  **vitesse de glissement** est la vitesse de la boule qui intègre la vitesse angulaire et la vitesse angulaire ainsi que l'influence du tapis sur la boule. Cette vitesse est noté $\vec{u}$ :


$$\vec{u} = \vec{v} + \vec{\omega} \times (-R\vec{k})$$


Le tapis "frotte" contre ce glissement, ce qui finit par transformer le glissement en **roulement pur**. C'est ce qui fait qu'une bille finit toujours par avancer normalement après un effet.

---

## 4. Modélisation Avancée : Sauts et Collisions

### 4.1. La dimension verticale ($v_z > 0$)

Dans "Le Coup Parfait", si vous frappez la bille avec une inclinaison vers le bas, la force de réaction du tapis peut projeter la bille en l'air (Jump Shot).

* **En l'air :** La bille suit une parabole parfaite. On ignore le tapis. Seule la gravité $g$ tire la bille vers le bas.
* **L'impact :** Quand la bille retombe, elle perd de l'énergie verticale selon un coefficient de restitution, mais conserve une grande partie de sa rotation.

### 4.2. Collision Bille-Bille : L'impulsion

Lorsqu'une bille en touche une autre, elles échangent une quantité de mouvement. Nous calculons le vecteur normal $\vec{n}$ (la ligne passant par les deux centres).


$$J = \frac{-(1 + e)v_{relative}}{\frac{1}{m_1} + \frac{1}{m_2}}$$


$J$ est l'impulsion qui change instantanément la direction des deux billes.

### 4.3. Analyse de Déformation Plastique Complète

Pour un réalisme extrême, nous ne considérons pas les billes comme des points. Lors du choc, les billes se compriment légèrement (de l'ordre du micromètre).

1. **Phase de compression :** L'énergie cinétique se transforme en énergie potentielle élastique.
2. **Phase de restitution :** La bille reprend sa forme et repousse l'autre.
3. **Perte plastique :** Une partie de l'énergie est perdue en chaleur et en vibrations (le "clac" du billard). Nous utilisons le modèle de **Hertz** pour calculer la surface de contact circulaire et la pression exercée, ce qui permet de simuler des chocs plus "mous" ou "secs" selon le matériau choisi.

---

## 5. Résolution Numérique : Le "Cerveau" Python

Le moteur physique utilise l'algorithme **Runge-Kutta 4 (RK4)**. Au lieu de calculer la position une seule fois par image, il divise chaque micro-seconde en 4 étapes pour prédire la courbe de la bille avec une précision de $99,9\%$. Cela permet d'éviter que les billes ne "traversent" les bandes ou les autres billes lors de vitesses élevées.

---

## 6. Lexique des Grandeurs Physiques

| Terme | Symbole | Unité (SI) | Explication simple |
| --- | --- | --- | --- |
| **Vitesse Linéaire** | $\vec{v}$ | $m/s$ | La vitesse de déplacement sur la table. |
| **Vitesse Angulaire** | $\vec{\omega}$ | $rad/s$ | La vitesse de rotation (l'effet). |
| **Coefficient de Restitution** | $e$ | sans unité | Le "rebond". $1$ = parfait, $0$ = s'arrête net. |
| **Friction Cinétique** | $\mu_c$ | sans unité | La "rugosité" du tapis qui ralentit la bille. |
| **Moment d'Inertie** | $I$ | $kg \cdot m^2$ | La difficulté à faire tourner la bille sur elle-même. |
| **Impulsion** | $J$ | $N \cdot s$ | La "poussée" subie pendant un choc très bref. |

---




