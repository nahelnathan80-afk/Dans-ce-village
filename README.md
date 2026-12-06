# ⚖️ Droit en Série

Ton cours de droit de **BUT GEA (1re année)** en **vidéo interactive** : Léa, 19 ans, lance son food truck *le Croc'Truck* avec Karim, et chaque notion du cours lui tombe dessus. Plume, un hibou prof de droit, raconte. Toutes les 90 secondes au plus, c'est à toi de jouer.

Le contenu juridique vient uniquement du cours (`DroitGea.pdf` et `Chapitre9_Institutions_europeennes.docx`).

## ▶️ Comment l'ouvrir

1. Télécharge le dossier complet (sur GitHub : **Code → Download ZIP**), puis dézippe-le. Il te faut **`index.html`** et, juste à côté, le dossier **`voix/`** (les voix des personnages).
2. **Double-clique** sur `index.html` : il s'ouvre dans ton navigateur (Chrome, Edge, Firefox ou Safari), même **hors ligne**.
3. Sur téléphone : le plus simple est d'ouvrir le lien de la version en ligne. Si tu copies les fichiers, garde bien `voix/` à côté d'`index.html`.

> Sans le dossier `voix/`, ça marche quand même : la vidéo prend la voix de ton appareil (ou le mode lecture).

## 🎮 Comment l'utiliser

| Bouton | Rôle |
|---|---|
| ▶ / ⏸ | Lecture / pause (ou touche **Espace**, ou un clic sur l'image) |
| ⏮ ⏭ | Scène précédente / suivante (touches **←** **→**) |
| Barre de progression | Clique n'importe où pour sauter. ◆ = interaction, ● = carte à retenir, ◆ rose = mini-boss |
| 1× | Vitesse : 0,75× · 1× · 1,25× · 1,5× |
| 🔊 | Coupe la voix pour **lire seulement** (les sous-titres défilent tout seuls), touche **M** |
| CC | Affiche / masque les sous-titres, touche **C** |
| ☰ Chapitres | Toutes les scènes, cliquables |
| 📒 Classeur | Toutes tes « cartes à retenir » (définition, exemple, article) |
| ⚙️ | Type de voix (studio ou appareil), chronos, effets sonores, remise à zéro |

- **La vidéo se met en pause toute seule** à chaque interaction : QCM, vrai/faux chrono, glisser-déposer, « tu es le juge », associer, trouve l'erreur, choix narratif… puis elle reprend.
- **Une erreur ne fait jamais perdre de points** : tu as l'explication tout de suite, et la question revient au mini-boss (« Revanche ») puis au Grand Procès final.
- **XP, niveaux, séries 🔥 et badges** : un badge par épisode, plus des badges de série.
- **Ta progression est sauvegardée** dans le navigateur : à la prochaine ouverture, le bouton « Reprendre » te ramène où tu en étais (si tu changes de navigateur ou de téléphone, tu repars de zéro).

### 🔊 La voix off
Chaque personnage a **sa propre voix**, enregistrée à l'avance (fichiers `voix/*.js`) : Plume le hibou raconte, et Léa, Karim, Noé, Inès, le juge, le vendeur, le boulanger… ont chacun la leur.
- Les voix sont générées avec **Chatterbox** (Resemble AI, licence MIT), un moteur de synthèse vocale récent, plus naturel et plus expressif. Chaque phrase est réécoutée automatiquement par une reconnaissance vocale (Whisper) : si elle n'est pas parfaitement comprise, elle est refaite, puis remplacée par **Piper** (voix françaises *siwis*, *upmc*, *tom*, *mls*) en dernier recours.
- Tout marche **hors ligne** et les voix sont **les mêmes sur tous les appareils**.
- Le son est réglé au même volume pour tous les personnages. La vitesse (0,75× à 1,5×) ne change pas la hauteur de la voix.
- Dans ⚙️ **Type de voix**, tu peux repasser sur la voix de ton appareil (Edge « Natural », Chrome « Google français », voix de ton téléphone).
- **iPhone** : si tu n'entends rien, coupe le mode silencieux et monte le volume.

## 📺 Épisodes

| | Épisode | Chapitre du cours | État |
|---|---|---|---|
| S1 · 1 | La règle du jeu | Ch. 1 · L'identification de la règle de droit | ✅ ~14 min |
| S1 · 2 | La pyramide des chefs | Ch. 2 · Le système juridique français | ✅ ~18 min |
| S1 · 3 | Tout ce que Léa possède | Ch. 3 · Les notions essentielles du droit civil | ✅ ~18 min |
| S1 · 4 | L'arnaque du camion | Ch. 4 · Le droit des contrats | ✅ ~16 min |
| S1 · 5 | L'orage | Ch. 5 · La responsabilité civile contractuelle | ✅ ~10 min |
| S2 · 6 | Qui dirige l'Europe ? | Ch. 9 · Les institutions européennes | ✅ ~12 min |
| S2 · 7 | Le voyage d'une loi européenne | Ch. 9 · Les institutions européennes | ✅ ~10 min |
| Final | Le Grand Procès | Les deux saisons : 20 questions, chrono facultatif | ✅ ~8 min |

Durées estimées, interactions comprises (elles dépendent de ta vitesse de réponse).

**Le Grand Procès** : 20 questions de tous les types sur les 7 épisodes. Mode chrono facultatif (sans pénalité, juste un record à battre). À la fin : ta note, ta mention, tes badges, et la liste des notions ratées avec un bouton **🎬 Revoir cette scène** qui t'emmène directement au passage qui l'explique. Puis un **rattrapage** avec les questions ratées pendant la saison.

## 📄 Les autres fichiers

- **`SCRIPT.md`** : le texte complet de la voix off, scène par scène, avec toutes les questions, réponses et cartes. Pratique pour réviser en lisant.
- **`VERIFICATION.md`** : le tableau de contrôle (durée de chaque scène, type d'interaction, aucune séquence passive de plus de 90 s, jamais deux interactions du même type à la suite).
- `voix/` : les voix des personnages (un fichier par épisode + `commun.js` pour les petites phrases « Bien vu ! », etc.).
- `tools/` : outils pour les développeurs (`tools/list-units.js` + `tools/gen-voice.py` génèrent les voix avec Chatterbox (ou `ENGINE=piper` pour la version rapide) ; `node tools/build-docs.js` régénère `SCRIPT.md` et `VERIFICATION.md` à partir de `index.html` ; `node tools/test.js` lance les tests automatiques sur ordinateur et téléphone, avec Playwright).
