# Modélisation Scientifique

> #### 420-SF4-RE | Projet d’intégration en sciences, informatique et mathématique
> 
## 1. Introduction

Le billard est souvent approximé pour avoir une vitesse de jeu agréable. Notre projet ne se contente pas de produire un jeu; il simule de manière réaliste le comportement d'une boule sur le tapis. L'objectif de ce document est de détailler l'aspect physique du projet en passant par le déplacement des boules dans l'espace 2D du tapis et la transmission d'énergie au niveau microscopique entre les boules en jeu. Le défi est de choisir la bonne méthode d'intégration pour simuler de manière réaliste les collisions entre les 16  boules sur le tapis. Deux méthodes éfficaces du point de vue de la conservation énergétique s'offre à nous. La charge de calcul est cependant différente entre les méthodes au même sens que la précision l'est aussi. Nous avons aussi un défi à relever qui concerne les collisions multiples (tunneling).

---

## 2. Hypothèses de Travail :

Pour qu'un ordinateur puisse calculer dans un temps raisonnable, nous devons faire des choix. Voici nos compromis :

* **Usure du tapis :** Nous considérons que le tapis a la même résistance partout. En réalité, l'usure crée des zones plus rapides, mais nous allons ignorer ce détail.
* **Négligence de l'air :** À la vitesse d'une bille ($< 36 \text{ km/h}$), l'air n'offre presque aucune résistance. Nous l'ignorons pour libérer de la puissance de calcul.
* **Espace 2D :** Nous allons restreindre l'espace à un environnement 2D pour augmenter la vitesse de calculs.

* **Intéraction entre les objets :** Contrairement aux modèles basiques qui disent "la bille rebondit", nous abordons les collisions du point de vue de la mécanique moléculaire.

---

## 3. Le Mouvement de la Bille


### Constat

La méthode d'intégration de Euler n'est pas idéale pour conserver l'énergie à long terme car elle mène à des divergences énergitiques. C'est pour cela que nous allons aborder le projet selon deux approches: la méthode de verlet pour une simulation rapide mais moins précise et la méthode de Runge-Kutta d'ordre 4 (RK4) pour une simulation plus précise, mais une charge de calcul plus importante.




## **Intégration par Verlet**

### Description

L'intégration de Verlet est une méthode qui analyse directement le changement de position selon la formule:
$$x_{n+1} \approx 2x_n(t) - x_n(t - \Delta t) + a(t)\Delta t^2$$

ou $x$ est la position, $t$ est le tempt et $a$ est l'accélération.

**Lors d'un déplacement:** 
$$\text{Accélération} = F_f / m$$

**Lors de l'impulsion initiale:** 
$$\text{Accélération} = F_{imp} / m$$

**Lors d'un contact:** 
$$\text{Accélération} = F_{k} / m$$





## **Intégration par Runge-Kutta (RK4)**

### Description

La méthode Runge-Kutta d'ordre 4 permet d'évaluer la variation d'un système en prenant la moyenne pondéré de 4 estimation de $t$ au sein de chaque $dt$. La logique mathématique de cette méthode est expliquée en détails dans le document **Modélisation-Math.md**, mais il est pertinent de mentionner que RK4 appellera une fonction $f(t, Y)$ ou $t$ est le temps et $Y$ est l'état actuel qui détermine la position pour un temps $t$ donné.

### **Définition physique de $f(t, Y)$ dans RK4**
La fonction $f(t, Y)$ représente la **dérivée** de l'état par rapport au temps. Son rôle physique est de transformer l'état actuel en "mouvement futur".
* La dérivée de la **position** est la **vitesse**.
* La dérivée de la **vitesse** est l'**accélération** (causée par la friction du tapis).
* La dérivée de la **vitesse angulaire** est l'**accélération angulaire** (couple / moment de force divisé par l'inertie).

Pour inclure le spin, l'état passe de 4 à 6 variables :
$$Y = \begin{pmatrix} x \\ y \\ v_x \\ v_y \\ \omega_z \\ \alpha_z \end{pmatrix}$$

L'équation de variation devient:
$$f(t, Y) = \begin{pmatrix} v_x \\ v_y \\ a_x \\ a_y \\ \alpha_z \\ \dot{\alpha}_z \end{pmatrix}$$

En pratique dans le moteur :
* $a_x$ et $a_y$ sont déterminés par le modèle de frottement tapis (glissement + roulement).
* $\alpha_z$ (accélération angulaire) est dérivé du couple de friction au point de contact lors de collisions.

L'intégrateur RK4 utilise ces dérivées pour calcular la valeur de $Y_{n+1}$ :
$$Y_{n+1} = Y_n + \frac{1}{6}(k_1 + 2k_2 + 2k_3 + k_4)$$


---
# **Modélisation de la Collision : Approche par Interaction Moléculaire et TOI**

Le moteur actuel combine deux concepts :

1. Calcul de la **Time of Impact (TOI)** pour chaque paire de corps dynamiques afin d'éviter le tunneling et d'assurer une simulation stable même à grande vitesse.
2. Résolution de collision par **impulsions** dérivées d'un modèle Kelvin-Voigt (ressort + amortisseur), un compromis entre réalisme matériel et simplicité de calcul.

#### **0. Détection précise d’impact (TOI)**

La **Time of Impact** (TOI) est la fraction du pas de temps pendant laquelle deux corps vont entrer en collision. Calculer la TOI permet de prévoir le moment exact du contact et de traiter la collision sans pénétration excessive.

- À chaque sous-intervalle de temps, le moteur calcule la TOI pour chaque paire dynamique (boule-boule, boule-paroi).
- Une TOI est valide si $0 \leq \text{TOI} \leq 1$ (collision pendant le pas de temps courant).
- Le moteur choisit la plus petite TOI et avance la simulation jusqu'à ce temps, puis applique la résolution de collision.
- Les collisions multiples dont la TOI est quasi-identique sont gérées ensembles pour éviter le “missed collision” ou “double correction”.

**TOI pour boule-boule (sphère vs sphère)**

On résout l'équation quadratique suivante pour la distance entre centres :

$$||\mathbf{p_a} + \mathbf{v_a} t - (\mathbf{p_b} + \mathbf{v_b} t)||^2 = (2R)^2$$

Définir :
- $\Delta \mathbf{p} = \mathbf{p_a} - \mathbf{p_b}$
- $\Delta \mathbf{v} = \mathbf{v_a} - \mathbf{v_b}$

L'équation devient :

$$a t^2 + b t + c = 0$$
avec
$$a = \Delta \mathbf{v} \cdot \Delta \mathbf{v}$$
$$b = 2 (\Delta \mathbf{p} \cdot \Delta \mathbf{v})$$
$$c = ||\Delta \mathbf{p}||^2 - (2R)^2$$

On prend la solution minimale $t$ positive (0..1) si elle existe.

**TOI pour boule-paroi**

On résout la projection sur la normale de la paroi :

$$t = \frac{R - (\Delta \mathbf{p} \cdot \mathbf{n})}{\mathbf{v} \cdot \mathbf{n}}$$

avec $\Delta \mathbf{p} = \mathbf{p} - \mathbf{p_{wall}}$ et $\mathbf{n}$ la normale unitaire de la paroi.

Cette approche garantit :
- pas de tunneling à grande vitesse ;
- une meilleure précision sur les collisions rapides et les petits intervalles de temps ;
- une base robuste pour appliquer le modèle d'impulsion Kelvin-Voigt sans dépassement dynamique.

#### **1. Force de compression normale (Kelvin-Voigt)**

Le modèle utilisé est toujours le modèle de Kelvin-Voigt, car il combine une partie élastique et une partie visqueuse :

$$F_n = k \delta + c \dot{\delta}$$

- $k$ : raideur de contact (K_STIFFNESS)
- $c$ : amortissement de contact (C_DAMPING)
- $\delta$ : pénétration (2R - distance entre centres)
- $\dot{\delta}$ : vitesse de fermeture normale (\text{delta_dot})

Dans le code, cette force n'est pas directement intégrée en tant que force appliquée dans l'étape de RK4. Elle sert à dériver le coefficient de restitution $e$ et donc l'impulsion normale.

#### **2. Restitution dérivée du contact amorti**

Pour représenter le rebond réel (poussée et pertes), on calcule :

- $m_{eff} = \frac{m_a m_b}{m_a + m_b}$
- $\omega_n = \sqrt{\frac{k}{m_{eff}}}$
- $\zeta = \frac{c}{2 m_{eff} \omega_n}$
- $\omega_d = \omega_n \sqrt{1 - \zeta^2}$
- $T_c = \frac{\pi}{\omega_d}$
- $e = \exp(-\zeta \omega_n T_c)$, clampé dans $[0,1]$

L'impulsion normale est ensuite :

$$J_n = (1 + e) \cdot m_{eff} \cdot \dot{\delta}$$

Cette formulation relie la restitution de la collision (énergie partiellement conservée) aux paramètres Kelvin-Voigt, plutôt qu'à un coefficient fixe.

#### **3. Résolution de vitesses normale/tangentielle et transfert de spin**

La vitesse relative au point de contact est décomposée en composantes normale et tangentielle :

- normale à la surface (parallèle à $\vec{n}$) :
  $$v_n = \vec{v}_{rel} \cdot \vec{n}$$
- tangentielle le long de la surface (dans la direction $\vec{t}$) :
  $$v_t = \vec{v}_{rel} - v_n \vec{n}$$

Pour deux boules A/B, au point de contact :

$$\vec{v}_{contact,A} = \vec{v}_A + R\omega_{A,z} \vec{t}$$
$$\vec{v}_{contact,B} = \vec{v}_B - R\omega_{B,z} \vec{t}$$

La vitesse relative de glissement est :

$$\vec{v}_{slip} = \vec{v}_{contact,A} - \vec{v}_{contact,B}$$

La tangente de glissement s'obtient en ôtant la composante normale :

$$\vec{t} = \vec{v}_{slip} - (\vec{v}_{slip} \cdot \vec{n})\vec{n}$$
$$\hat{t} = \frac{\vec{t}}{||\vec{t}|| + \varepsilon}$$

où $\varepsilon$ est un petit terme (ex. $10^{-9}$) pour éviter la division par zéro.

L'impact normal est appliqué par l'impulsion:

$$\vec{J}_n = J_n \vec{n}, \quad J_n = (1 + e) m_{eff} v_n$$

L'impulsion tangentielle de friction est :

$$\vec{J}_t = \mu \cdot |J_n| \hat{t}$$

### Mise à jour des vitesses linéaires

Pour chaque boule, après collision :

$$\vec{v}' = \vec{v} + \frac{\vec{J}_n + \vec{J}_t}{m}$$

### Mise à jour des vitesses angulaires (couple/torque)

Le couple dû à la friction tangentielle appliquée à distance R du centre :

$$\vec{\tau} = R (\vec{n} \times \vec{J}_t) = R (n_x J_{t,y} - n_y J_{t,x}) \hat{z}$$

Puis l'évolution angulaire :

$$\omega'_z = \omega_z + \frac{\tau_z}{I}$$

avec le moment d'inertie d'une boule solide :

$$I = \frac{2}{5} m R^2$$

Ces relations permettent de traduire l’effet de la force de friction tangentielle en modification de spin (English) et en échange d’énergie rotationnelle/linéaire.

---

* **Le terme élastique ($k \delta$) :** Représente la raideur moléculaire (Loi de Hooke). Plus les molécules sont compressées, plus la force de rappel est grande.
* **Le terme de dissipation ($c \dot{\delta}$) :** Représente l'amortissement interne. C'est ici que l'énergie est convertie en vibrations sonores et en énergie thermique. La vitesse de compression $\dot{\delta}$ détermine la part d'énergie cinétique qui ne sera pas restituée après le choc.

#### **2. Friction de Surface et Transfert de Spin**

À l'instant du contact, les surfaces des boules ne glissent pas parfaitement l'une sur l'autre ; elles interagissent via une force de friction tangentielle $F_t$. Cette force est responsable de l'échange de vitesse angulaire (spin).

La force de friction dépend de la vitesse relative au point de contact ($\vec{v}_{rel}$) et du coefficient de friction moléculaire $\mu$ :


$$F_t = \mu F_n$$

#### **3. Création du Moment de Force ($\tau$)**

Cette force tangentielle $F_t$, appliquée à la périphérie de la boule, crée un **moment de force** (ou couple) qui modifie directement l'accélération angulaire de la bille.

Le moment de force est calculé par le produit vectoriel entre le rayon de la bille et la force de friction :


$$\tau = R \times F_t$$

#### **4. Équations de mouvement résultantes**

Pour prévoir le changement de trajectoire et de rotation, nous utilisons la relation fondamentale de la dynamique pour les corps en rotation :

* **Accélération linéaire :** $a = \frac{\sum F}{m}$ (incluant $F_n$ et $F_t$).
* **Accélération angulaire :** $\alpha = \frac{\tau}{I}$ (où $I = \frac{2}{5} m R^2$ est le moment d'inertie d'une sphère pleine).

---
# **Modélisation du frottement du tapis**

Le tapis de billard exerce une force de résistance qui dépend de l'état cinétique de la boule. On distingue deux types de frottements qui agissent simultanément ou successivement pour ralentir le mouvement.

#### **1. Le Frottement Glissant (Coup initial)**

Lorsqu'une queue de billard frappe la boule, celle-ci commence souvent par "glisser" sur le tapis avant de se mettre à rouler naturellement. Durant cette phase, la vitesse au point de contact avec le tapis n'est pas nulle.

* **Force de frottement cinétique :** $F_g = \mu_c \cdot m \cdot g$
* **Direction :** Toujours opposée au vecteur vitesse relative du point de contact.
* **Effet :** Cette force réduit la vitesse linéaire ($v$) tout en augmentant la vitesse angulaire ($\omega$) par création d'un moment de force, jusqu'à ce que la condition de roulement pur soit atteinte.

#### **2. La Condition de Roulement Pur**

La transition s'arrête lorsque la vitesse du point de contact avec le tapis devient nulle. Mathématiquement, cela se produit quand :


$$v = R \cdot \omega$$


À cet instant précis, la boule ne "griffe" plus le tapis ; elle roule parfaitement. Le frottement glissant disparaît au profit d'une force beaucoup plus faible : la résistance au roulement.

#### **3. La Résistance au Roulement**

Une fois que la boule roule, elle continue de ralentir jusqu'à l'arrêt complet. Ce phénomène est dû à la micro-déformation du tapis (le "creux" que la boule forme sous son poids).

* **Modélisation :** On utilise un coefficient de résistance au roulement $\mu_r$.
* **Force résultante :** $F_r = \mu_r \cdot m \cdot g$
* **Physique du tapis :** Un tapis "rapide" aura un $\mu_r$ très faible, tandis qu'un tapis épais ou usé ralentira la boule beaucoup plus vite.

#### **4. Dissipation de l'Énergie (Modèle de décélération)**

Pour prévoir l'arrêt de la boule, nous appliquons une décélération constante qui combine ces effets :

1. **Phase de glissement :** Décélération forte.
2. **Phase de roulement :** Décélération faible.

---

#### **Variables clés pour le modèle :**

* **$\mu_c$ :** Coefficient de friction cinétique.
* **$\mu_r$ :** Coefficient de résistance au roulement.
* **$R$ :** Rayon de la boule.
* **$m$ :** Masse de la boule.
* **$g$ :** Accélération de la pesanteur ($9.81 \text{ m/s}^2$).
---
## Bibliographie
 **Articles et sources en ligne:**
- Wikipédia. (2021). Intégration de Verlet. [🡥](https://fr.wikipedia.org/wiki/Int%C3%A9gration_de_Verlet)
- Wikipédia. (2026). Méthode Runge-Kutta. [🡥](https://en.wikipedia.org/wiki/Runge%E2%80%93Kutta_methods)
- Wikipédia. (2022). Physique du billard. [🡥](https://fr.wikipedia.org/wiki/Physique_du_billard)

**Discussion avec une intelligence artificielle:**

Google Gemini (3 Flash).

 Structuration des concepts de mécanique moléculaire (Kelvin-Voigt), définition du vecteur d'état pour l'intégration RK4 et clarification sur la transition glissement-roulement sur un tapis de billard. Consulté le 2 mars 2026.

 Implementation de la formule de kelvin-Voigt selon l'impulsion au lieu de simplement la force, explication de la résolution du temps pour trouver le time of impact et formules pour actualisé la vitesse après un impact. Consulté le 2 avril 2026