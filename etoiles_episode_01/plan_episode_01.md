# Épisode 1 — « Dans mon village, chaque enfant a une étoile »

Document à valider AVANT toute dépense de crédits.

## 0. Méthode choisie

- **Images de départ** : Gemini (meilleur modèle d'image dispo), 9:16, résolution maximale, avec les fiches personnages en référence.
- **Animation** : chaque image est animée par **Veo** (Google, même clé Gemini) en clip vertical 9:16 1080p de 4 s, coupé à la durée du plan (2 à 3 s). Le son généré par Veo est **supprimé** : on n'entend que la voix.
- **Texte du livre** : le prénom « Lino » qui s'efface lettre par lettre est **incrusté par moi** au montage (écriture manuscrite, effacement lettre par lettre), pour qu'il soit parfaitement écrit. Veo déforme souvent le texte.
- **Voix** : ElevenLabs, voix Grégory - Dynamic, Eleven v4 (repli v3), endpoint avec timestamps.
- **Montage** : mes outils des doudous (sous-titres karaoké, .srt, fondus courts, export H.264 CRF 18 slow 30 i/s, AAC 192 kbps). Mot prononcé en **doré**.
- **Coût estimé Veo** : 44 clips × 4 s ≈ 176 s de vidéo, plus environ 20 % pour les clips à refaire. Avec **Veo 3.1 Fast**, compte environ 25 à 35 $. Avec Veo 3.1 standard, environ 70 à 90 $ (tarifs Google indicatifs, à vérifier sur ton compte). Je propose **Fast**.

---

## 1. Script corrigé

Relecture faite : aucune faute d'orthographe ni d'accent. Je n'ai changé que la typographie : espaces insécables avant « : », « ? » et « ! », guillemets « » avec espaces insécables, « … » en un seul caractère. « elle a dit » reste tel quel : c'est le ton parlé du narrateur, voulu.

```
[whispers] Dans mon village… chaque enfant a une étoile dans le ciel. [pause] [serious] Et cette nuit… la mienne s'est éteinte.

Mon village s'appelle Hautelune. Quand un bébé naît, la Gardienne des Étoiles monte dans sa tour… et elle allume une étoile rien que pour lui.

[softly] Chaque soir, avant de dormir, on dit bonne nuit à notre étoile. La mienne, c'est la petite, juste à droite de la lune.

Les grands nous l'ont toujours promis : une étoile, ça ne s'éteint jamais.

Hier soir, je me suis penché à ma fenêtre. J'ai dit bonne nuit…

[pause] Elle a clignoté. Une fois. Deux fois.

[whispers] Et elle s'est éteinte.

[nervous] J'ai couru dans la chambre de ma mère. Je l'ai réveillée. Je lui ai dit : « Maman, mon étoile ! »

[pause] Elle m'a regardé… comme si elle ne m'avait jamais vu. [serious] « Qui es-tu ? »

Je suis sorti dans la rue. Mon meilleur ami est passé devant moi sans me voir. Même mon chien a grogné.

Alors j'ai couru jusqu'à la tour de la Gardienne.

Elle m'attendait. Elle n'avait pas l'air surprise.

Elle a ouvert un immense livre, rempli de prénoms d'enfants. Et j'ai vu le mien… [pause] qui s'effaçait, lettre après lettre.

[serious] « Tu as jusqu'au lever du soleil », elle a dit.

Puis elle m'a fait regarder dans le grand télescope.

Juste à droite de la lune… [pause] une nouvelle étoile venait de s'allumer. À la place de la mienne.

Et en bas, dans le village… à la fenêtre de ma maison… [whispers] il y avait un garçon. Il me ressemblait trait pour trait. Et ma mère le serrait dans ses bras.

[pause] [serious] Quelqu'un a pris ma place. Et il me reste jusqu'au lever du soleil.

[whispers] Est-ce que je cours chez moi… ou est-ce que j'écoute la Gardienne ? Dis-le-moi en commentaire. La partie 2 arrive très vite.
```

Environ 330 mots, soit 1 min 45 à 2 min de voix. Le silence d'1 s après « Et elle s'est éteinte. » est ajouté sur le plan du ciel vide. Si besoin, j'ajuste uniquement les pauses.

---

## 2. Fiches personnages (répétées dans chaque prompt)

**STYLE** (tous les prompts) :
> Stylized 3D animated film look with blocky toy-like characters: cylindrical heads, rectangular blocky torsos and limbs, simple but expressive faces (glossy round eyes, small mouth, soft eyebrows), soft plastic and knitted-fabric materials. The world is also built from chunky blocks: stone-block alleys, pointed block roofs, block mountains. Deep blue and violet night sky full of twinkling golden stars, warm golden lantern light, soft cinematic lighting, volumetric glow, vertical 9:16, highly detailed, sharp focus. No text, no letters, no logo, no watermark.

**LINO** (le héros) :
> LINO: a 9-year-old blocky boy, cylindrical head, chunky curly brown hair, big round dark-brown eyes, rosy cheeks, mustard-YELLOW knitted scarf, small golden star-shaped pendant on a cord around his neck, navy-blue sweater, brown trousers, small brown boots.

**LA MÈRE** :
> THE MOTHER: a gentle blocky woman, chestnut hair tied in a low bun, soft kind face, long light cream nightgown.

**LA GARDIENNE DES ÉTOILES** :
> THE STAR KEEPER: an old blocky woman, very long silver braid over one shoulder, small round golden-rimmed glasses, wrinkled kind but mysterious face, a large midnight-blue cape embroidered with small golden stars. A black cat with golden eyes is often near her.

**LE DOUBLE** :
> THE DOUBLE: exactly the same boy as LINO (same face, curly brown hair, navy sweater, star pendant) BUT his knitted scarf is GREY, and his eyes hold a tiny cold star-like glint.

**Secondaires** (fiches courtes) : le meilleur ami (garçon en blocs, casquette rouge, veste verte) et le chien (petit chien en blocs, beige et blanc, oreilles tombantes).

**Ambiances** :
- F (féerique, début) : warm golden lanterns, magical twinkling stars, cosy.
- T (tension, milieu) : colder blue light, fewer lanterns, long shadows.
- G (glacé, fin) : cold silver-blue moonlight, mist, muted colors, eerie silence, still family-friendly.

---

## 3. Indices cachés (indices.txt)

1. **Plan 01** : dans le ciel étoilé, une **deuxième étoile déjà éteinte** (un petit point gris et terne parmi les étoiles dorées, en haut à gauche).
2. **Plans 07, 30, 34** : le **chat noir de la Gardienne** fixe toujours Lino, quel que soit l'endroit où il est.
3. **Plan 26** (Lino seul dans la rue) : tout au fond de la ruelle, une petite silhouette avec une **écharpe grise** tourne au coin, bien avant la révélation.

---

## 4. Plans (44) : image de départ et mouvement Veo

Chaque prompt d'image = STYLE + ambiance + description + fiches des personnages présents. Le mouvement Veo est donné en dernière colonne. LP = plan large, GP = gros plan.

| # | Voix | Plan | Image de départ | Mouvement (Veo) |
|---|---|---|---|---|
| 01 | « Dans mon village… » | LP | Night sky above pointed block roofs, hundreds of twinkling golden stars, a crescent moon; one dull grey dead star top-left (indice 1). F | Stars twinkle, slow upward camera tilt |
| 02 | « …chaque enfant a une étoile dans le ciel. » | GP | A small golden star right of the moon, glowing softly. F | Star pulses gently, light rays shimmer |
| 03 | « Et cette nuit… la mienne s'est éteinte. » | GP | Same small star flickering weakly. T | Star flickers then fades to dark |
| 04 | « Mon village s'appelle Hautelune. » | LP | Hautelune perched on a blocky mountain at night: pointed roofs, stone-block alleys, golden lanterns, an old observation tower at the very top. F | Slow drone push-in, lantern lights flicker |
| 05 | (suite) | moyen | Stone-block alley with hanging golden lanterns, pointed roofs, snowy peaks behind. F | Lanterns sway, slow dolly forward |
| 06 | « Quand un bébé naît… » | LP | The tall old observation tower at the top of the village, a glowing window at its summit. F | Slow tilt up the tower, stars twinkle |
| 07 | « …la Gardienne des Étoiles monte dans sa tour… » | moyen | THE STAR KEEPER climbing a spiral stone staircase with a lantern, black cat on the steps behind. F | She climbs, cape flows, cat follows |
| 08 | « …et elle allume une étoile… » | moyen | THE STAR KEEPER at the top of the tower raising both hands, a golden spark rising to the sky. F | Spark rises and bursts into a new star |
| 09 | « …rien que pour lui. » | GP | A blocky mother holding a newborn at a window, a new star shining above. F | Baby stirs, starlight sparkles |
| 10 | « Chaque soir, avant de dormir… » | LP | Row of block houses, children at lit windows waving at the stars. F | Children wave, stars twinkle |
| 11 | « …on dit bonne nuit à notre étoile. » | GP | A little blocky girl at her window blowing a kiss to the sky. F | She blows a kiss, curtain moves |
| 12 | « La mienne, c'est la petite… » | moyen | LINO at his window pointing up at the sky, smiling. F | He points, scarf moves in the breeze |
| 13 | « …juste à droite de la lune. » | GP | The moon with a small bright star just to its right. F | Slow push-in, star twinkles |
| 14 | « Les grands nous l'ont toujours promis… » | moyen | Blocky adults by a fireplace tucking children into bed, warm light. F | Adult tucks blanket, fire flickers |
| 15 | « …ça ne s'éteint jamais. » | GP | LINO's hand holding his golden star pendant, softly glowing. F | Pendant glows and pulses |
| 16 | « Hier soir, je me suis penché à ma fenêtre. » | LP | Outside view of LINO leaning out of his round window, house on the stone alley. F→T | He leans out, lantern flickers |
| 17 | « J'ai dit bonne nuit… » | GP | LINO's face at the window whispering, stars reflected in his eyes. T | Lips move softly, eyes blink |
| 18 | « Elle a clignoté. Une fois. Deux fois. » | GP | The small star right of the moon, flickering. T | Star blinks twice |
| 19 | (suite) | GP | LINO's worried face, eyebrows raised. T | He frowns, eyes widen |
| 20 | « Et elle s'est éteinte. » + **1 s de silence** | GP | The moon with an EMPTY dark spot just to its right, other stars still twinkling. G | Very slow push-in, nothing else moves |
| 21 | « J'ai couru dans la chambre de ma mère. » | LP | LINO running down a dark wooden hallway, moonlight stripes. T | He runs toward the camera |
| 22 | « Je l'ai réveillée. » | moyen | LINO shaking THE MOTHER awake in her bed. T | She opens her eyes, sits up |
| 23 | « Maman, mon étoile ! » | GP | LINO shouting, pointing to the window, scared. T | He points, mouth open |
| 24 | « Elle m'a regardé… » | GP | THE MOTHER's face, blank, cold stare as if at a stranger. G | Slow push-in, she blinks slowly |
| 25 | « Qui es-tu ? » | LP | THE MOTHER pulling her blanket up, LINO small in the doorway. G | She leans back, Lino freezes |
| 26 | « Je suis sorti dans la rue. » | LP | LINO alone in an empty stone alley at night; far at the end, a small figure with a GREY scarf turns the corner (indice 3). G | Lino walks, the far figure disappears |
| 27 | « Mon meilleur ami est passé devant moi… » | moyen | The best friend (red cap, green jacket) walking past LINO without looking at him. G | Friend walks by, Lino turns his head |
| 28 | « Même mon chien a grogné. » | GP | A small blocky beige dog growling at LINO, still cute. G | Dog growls, ears back |
| 29 | « Alors j'ai couru jusqu'à la tour… » | LP | LINO running up a winding block path toward the tower. G | He runs up the path, scarf flying |
| 30 | « Elle m'attendait. » | LP | THE STAR KEEPER at the top of the stairs with a lantern, black cat staring at LINO (indice 2). G | Lantern sways, cat stares |
| 31 | « Elle n'avait pas l'air surprise. » | GP | THE STAR KEEPER's calm face behind round glasses. G | Glasses glint, slight nod |
| 32 | « Elle a ouvert un immense livre… » | moyen | A huge old book opening on a lectern, golden glow from its pages, blank parchment. G | Book opens, pages turn |
| 33 | « …j'ai vu le mien… qui s'effaçait… » | GP | Close-up of a blank parchment page (the name « Lino » is added in post-production, fading letter by letter). G | Subtle glow, dust particles |
| 34 | « Tu as jusqu'au lever du soleil » | GP | THE STAR KEEPER speaking, black cat behind her still staring (indice 2). G | Her mouth moves, cat's eyes glow |
| 35 | « Puis elle m'a fait regarder dans le grand télescope. » | LP | LINO at a giant brass telescope under the observatory dome. G | He bends to the eyepiece |
| 36 | « Juste à droite de la lune… » | GP | The moon in the telescope view. G | Slow zoom |
| 37 | « …une nouvelle étoile venait de s'allumer. » | GP | A new silver-white star igniting right of the moon. G | Star bursts into light |
| 38 | « Et en bas, dans le village… » | LP | High-angle view down on the village, one lit window on LINO's house. G | Slow descending camera |
| 39 | « …il y avait un garçon. » | moyen | THE DOUBLE at the window, grey scarf, star glint in his eyes. G | He turns his head slowly |
| 40 | « …ma mère le serrait dans ses bras. » | moyen | THE MOTHER hugging THE DOUBLE at the window, he looks up toward the tower with a tiny smile. G | Hug, double's eyes glint |
| 41 | « Quelqu'un a pris ma place. » | LP | LINO alone at the top of the tower facing the vast sky. G | Wind in his scarf, slow pull-back |
| 42 | « …jusqu'au lever du soleil. » | LP | Far horizon over block mountains, a faint pale glow of dawn approaching. G | Glow slowly brightens |
| 43 | « Est-ce que je cours chez moi… » | moyen | LINO looking down at the village, THE STAR KEEPER standing behind him in the dark. G | Lino turns his head between the two |
| 44 | « Dis-le-moi en commentaire… » + texte final | moyen | LINO alone at the top of the tower, back view, the empty spot in the sky, his star pendant dull; dark sky in the upper half for the text. G | Very slow push-in, wind |

Texte final : « Partie 2 ? Je cours chez moi ou j'écoute la Gardienne ? 👇 »

---

## 5. Étapes et dépenses

1. Voix ElevenLabs (1 génération), vérifiée.
2. 4 fiches de référence (Lino, la mère, la Gardienne, le double), puis **3 images test** pour toi : Lino, la Gardienne, le double.
3. 44 images de départ, vérifiées une par une (mains, visages, couleur d'écharpe, cohérence).
4. 2 ou 3 clips Veo de test, puis les 44 clips. Chaque clip raté est refait.
5. Montage, contrôle final, livraison dans `etoiles_episode_01/`.

Ensuite : les doudous refaits dans le même style animé.
