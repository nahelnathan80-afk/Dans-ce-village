# Journal du projet « Dans cette ville » — générateur de vidéos

Ce fichier résume tout ce qui a été fait, les choix pris et comment reprendre
le travail si la session cloud est perdue. Il est mis à jour au fil du travail.

Branche de travail : `claude/video-generator-dans-cette-ville-2mn6k8`

---

## 1. Où en est-on ? (26/11/2026, 20 h 50 heure de Paris)

| Élément | État |
|---|---|
| Générateur (`src/dcv/`, scripts) | ✅ terminé, commité |
| Scénario `episodes/leo_hier/scenario.json` (14 plans) | ✅ validé par toi |
| 13 voix de Grégory (ElevenLabs) dans `episodes/leo_hier/voix/` | ✅ commitées |
| 1er aperçu (voix temporaire Piper) | ✅ poussé, puis remplacé |
| Aperçu avec la voix de Grégory (540×960, 81,8 s) | ✅ poussé (checklist OK, -14,2 LUFS) |
| Rendu FINAL 1080×1920 | ✅ poussé : `output/leo_hier/leo_hier.mp4`, 81,8 s, 46 Mo, -14,2 LUFS, toute la checklist est OK |

### Si la session est perdue, comment reprendre
1. Ouvre une nouvelle session Claude Code sur ce dépôt, sur la branche ci-dessus.
2. Demande : « Lis JOURNAL.md, puis lance `./scripts/make_episode.sh leo_hier final` ».
   - `setup.sh` réinstalle tout automatiquement (≈ 3 min).
   - ⚠ Une tâche en arrière-plan est coupée au bout de 2 h : relancer la même commande
     reprend le rendu là où il s'était arrêté.
   - Si le cache (`cache/`) a été perdu avec l'ancienne session, le final repart de
     zéro (≈ 4 h). S'il existe encore, le rendu reprend où il s'était arrêté.
3. À la fin, le MP4 est commité et poussé tout seul (il fait moins de 100 Mo).

---

## 2. Choix techniques (et pourquoi)

- **Le prototype** sur la branche `claude/epic-mccarthy-pfcf2s` était en
  Remotion/Three.js, sans `src/dcv/`. On a donc créé `src/dcv/` en Python + Blender,
  comme demandé.
- **Blender** : installé comme module Python (`bpy` 5.3) depuis PyPI. download.blender.org
  et github.com sont bloqués dans l'environnement, mais PyPI suffit.
- **Rendu sans GPU** : Eevee fonctionne en mode headless grâce à Mesa (EGL « surfaceless »).
  Mesures sur 4 cœurs CPU :
  - le coût dépend surtout du nombre d'échantillons, pas de la résolution ;
  - Eevee à 1 échantillon : ≈ 1,1 s/image en 540×960 sans ombres ;
  - Eevee à 1 échantillon : ≈ 5,5 s/image en 1440×2560 avec les ombres du soleil ;
  - Cycles est plus lent pour un résultat moins propre ; Workbench est trop terne.
- **Presets** :
  - `apercu` : 540×960, sans ombres, 1 image sur 2 rendue (environ 25 min par épisode).
  - `final` : rendu en 1440×2560 puis réduit en 1080×1920 (lissage des contours), ombres
    actives (environ 4 h par épisode).
- **Voix** :
  1. le MP3 déposé dans `voix/` ;
  2. sinon ElevenLabs par l'API (clé à mettre dans l'environnement) ;
  3. sinon Piper (voix temporaire), et espeak-ng si Piper manque.

  Les voix de leo_hier ont été générées avec le **connecteur ElevenLabs** de Claude :
  - voix « Grégory - Dynamic » (`ctilxqiD5xHFsAqEwjvS`), modèle `eleven_multilingual_v2`,
    une prise par plan ;
  - environ 1 000 crédits utilisés sur les 10 000 du plan gratuit ;
  - flow ElevenLabs utilisé : `O0Fo0WAWDuQNQgiwM4RZ`.
  - ⚠ La première clé API saisie était refusée (« Invalid API key »). C'est inutile
    depuis qu'on passe par le connecteur.
  - ⚠ Le plan gratuit d'ElevenLabs impose de créditer ElevenLabs et interdit l'usage
    commercial. Si tu veux monétiser sur TikTok, il faut un plan payant.
- **Réseau** : le site `elevenlabsusercontent.com` a été ajouté aux sites autorisés de
  l'environnement `dans-ce-village`, pour télécharger les MP3 générés.
- **Timing des sous-titres** : whisper.cpp (`pywhispercpp` + modèle `ggml-base` de
  Hugging Face), puis recalage sur le texte exact du scénario.
- **Musique** : `musique/theme_par_defaut.mp3`, une boucle originale de 32 s
  synthétisée par `tools/make_music.py`, donc libre de droits.
- **Son** :
  - la musique baisse quand la voix parle (ducking) et sur les plans `baisse` ;
  - elle s'arrête net sur un plan `coupe`, puis reprend en fondu de 1,5 s au plan suivant ;
  - normalisation loudnorm en 2 passes à -14 LUFS, puis correction de gain si besoin.

---

## 3. Corrections faites après avoir regardé les images (étape 3)

- La foule était différente à chaque lancement (hasard de Python) : on utilise
  maintenant un hasard fixe (crc32), donc l'aperçu et le final sont identiques.
- Couleurs trop ternes avec AgX : passage à la transformation « Standard », plus
  une exposition adaptée à chaque ambiance (intérieurs -0,35).
- Les plans larges de rue étaient trop loin : caméra rapprochée, et un vrai travelling
  latéral pour la foule.
- Gros plans visage trop serrés : c'est maintenant un plan « visage + compteur »,
  tête vers 45 % de la hauteur, compteur hors de la bande du haut.
- Compteurs longs (AUJOURD'HUI, 12 ANS 4 MOIS) : la pastille s'élargit, et la caméra
  recule selon la largeur du compteur.
- Plans par-dessus l'épaule : le compteur de la personne vue de dos est masqué,
  ainsi que sa bulle de pensée.
- Les figurants qui bouchent la vue sur le sujet sont retirés le temps du cadrage
  (sauf dans les plans d'ensemble).
- Pas de figurant devant l'affiche-indice du plan 1.
- Cuisine (indice du plan 6) : nappe rouge pour que les 2 assiettes blanches se voient ;
  plongée grand angle qui montre les 3 chaises ; suspension retirée (la caméra passait
  dedans).
- Miroir : faux miroir robuste (une ouverture dans le mur, avec une copie symétrique
  de la pièce derrière). Le compteur HIER n'apparaît que dans le reflet
  (`"compteur_reflet": true`).
- Câlin du papa (plan 2) : la famille est face caméra, le papa enlace son enfant à
  la bonne hauteur et regarde au loin.
- Bulles BD placées à côté de la tête, pour ne pas cacher le compteur ni le visage ;
  étiquettes de nom à côté du visage quand le compteur est trop haut.
- Photo de l'autel et lumière des bougies surexposées : corrigées.
- Ambiance violette du plan 14 trop saturée : adoucie.
- Sous-titres agrandis (118 px pour 1080 de large, contour de 11 px), largeur limitée
  pour ne pas toucher la colonne de droite de TikTok.
- Durée : avec Grégory, qui parle plus vite, l'épisode tombait à 66,6 s. Ajout de
  `"pause_apres_voix": 1.1` et de durées minimales sur les plans forts → **81,8 s**.

---

## 4. Checklist de l'épisode (dernier rapport)

- [x] La 1re phrase commence par « Dans cette ville, ».
- [x] Aucune phrase de plus de 12 mots (maximum : 12).
- [x] Le cadrage change au moins toutes les 2 s (cadrage le plus long : 2,00 s).
- [x] Indices du plan 1 (affiche + Inès « AUJOURD'HUI ») et du plan 6 (3 chaises,
      2 assiettes) bien visibles.
- [x] Musique sans silence (minimum -53 dBFS hors coupure voulue) et -14,2 LUFS.

---

## 5. Fichiers importants

```
scripts/setup.sh           réinstalle tout (à chaque nouvelle session)
scripts/make_episode.sh    LA commande : <nom> [apercu|final] [--controle] [--plans …] [--no-push]
src/dcv/                   le générateur (voir README.md → Architecture)
personnages/*.json         Léo, Maman, Sam, M. Paul, le prof, Inès (+ figurants/)
episodes/leo_hier/         scénario + voix
episodes/_exemple/         exemple commenté pour créer un nouvel épisode
musique/theme_par_defaut.mp3
output/leo_hier/           vidéo + rapport (les seuls fichiers de sortie commités)
README.md                  format du scénario + guide iPad
```

---

## 6. Historique

| Heure (UTC) | Action |
|---|---|
| 13 h 55 | Exploration : dépôt vide, prototype Remotion sur une autre branche. Tests : bpy/Eevee/Mesa, whisper.cpp, Piper, police. |
| 14 h 05 | Scénario leo_hier proposé, puis validé. |
| 14 h 10 – 14 h 45 | Écriture du générateur complet, de setup.sh et des personnages. |
| 14 h 45 – 15 h 00 | Planches de contrôle (1 image par cadrage) et 3 séries de corrections. |
| 15 h 00 – 15 h 20 | 1er aperçu complet (25 min), checklist et push. |
| 15 h 45 – 16 h 10 | Connecteur ElevenLabs : 13 voix de Grégory (avec des refus « busy » du plan gratuit). |
| 16 h 11 | Aperçu avec la voix de Grégory lancé, puis enchaînement automatique sur le FINAL. |
| 16 h 35 | Aperçu poussé : 81,8 s, -14,2 LUFS, toute la checklist est OK. Le FINAL démarre (≈ 3,8 s par image en réalité). |
| 18 h 32 | Rendu FINAL coupé après 2 h (limite d'une tâche en arrière-plan) : plans 1 à 8 finis, plan 9 à 114/212 images. Relancé aussitôt, il reprend depuis le cache. Fin estimée vers 19 h 55 UTC (20 h 55 heure de Paris). |
| 19 h 48 | ✅ FINAL terminé et poussé (`b748b4f`) : 1080×1920, 30 i/s, 81,8 s, 46 Mo, -14,2 LUFS. Durée totale de rendu ≈ 3 h 15 (coupure comprise). |

## 7. Défaut connu, à corriger si tu le veux
- Plan 14, dernier gros plan : la bulle « Toi aussi, tu les vois ? » cache en partie le
  compteur AUJOURD'HUI d'Inès, et sa pointe descend sur son visage. Pour corriger : placer
  la bulle sur le côté dans les gros plans, puis `./scripts/make_episode.sh leo_hier final`
  (seuls la finition du plan 14 et le montage sont refaits, ≈ 10 min).

---

## 8. Épisode 04 « Villa Kado » (27/11/2026)

- ✅ **Final poussé** : `output/ep04-villa-kado/ep04-villa-kado.mp4`, 1080×1920, 30 i/s, 99,1 s, 48 Mo,
  -14,3 LUFS. Toute la checklist est OK (cadrage le plus long : 2,00 s ; phrase la plus longue : 10 mots).
- 17 voix de Grégory générées avec le connecteur ElevenLabs (≈ 900 crédits ; flow `TqJfctZF49HFlHecFfnl`).
- Nouveaux éléments réutilisables :
  - `hud.py` : pastille du haut (comptage, saut, emballement, explosion qui déborde)
  - `endcard.py` : carte-question finale
  - `fx.py` : flash, rembobinage VHS, pluie, ZZZ
  - 4 décors : villa_exterieur, villa_interieur, maison_yanis, chambre_amis
  - 6 ambiances, le preset `zoom_brusque` et le paramètre de cadrage `angle`
  - actions dormir, filmer, frapper, rouler, pousser, plus porter un canapé
  - vêtements à motifs, façade invisible pour la caméra
- Rendu final : ≈ 3 h, avec une coupure à 2 h et un redémarrage du conteneur ; reprise depuis le cache sans perte.

---

## 9. Épisode 05 « Couvre-feu » (27/11/2026)

- ✅ **Final poussé** (`873efe1`) : `output/ep05-couvre-feu/ep05-couvre-feu.mp4`, 1080×1920, 30 i/s,
  98,0 s, 37,6 Mo, -14,1 LUFS. Toute la checklist est OK (cadrage le plus long : 1,97 s ; phrase la plus longue : 10 mots).
- Concept : à 21 h, tout le monde doit être rentré. Nora cherche le ALLO DOUDOU de son frère.
- Voix : « Julia - Warm French Narrator » (`mNu8EQcIlFZdOJs7yfhe`), 17 voix générées avec le connecteur ElevenLabs (≈ 1 000 crédits).
- Le mot « doudou » a été remplacé par « ALLO DOUDOU » partout : voix des plans 4, 8 et 14, bulle du plan 4 et carte-question.
- Nouveaux éléments réutilisables :
  - décor `parc` ; rue avec `lampadaires: rouges|extinction`, `volets: tombent` et l'emplacement `horloge_ville`
  - 4 ambiances de nuit : nuit_rouge, nuit_bleue_froide, soir_lampe, nuit_chambre
  - expression `souriant_fige` ; action `courir` ; brouillard ; sons synthétisés (cloche, cœur, grincement, porte, volet, pas, extinction)
  - pastille au format `temps` avec `retard`
  - pause réglable par plan (`pause_apres_voix`) ; musique `theme_nuit`
- Rendu final : ≈ 4 h de calcul (≈ 5,5 s par image), avec 2 coupures (limite de 2 h) et un redémarrage de session ; reprise depuis le cache sans perte.

---

## 10. Épisode 06 « Le Reflet » (27/11/2026)

- ✅ **Final poussé** (`e2bcba9`) : `output/ep06-le-reflet/ep06-le-reflet.mp4`, 1080×1920, 30 i/s, 76,2 s,
  22,7 Mo, -14,1 LUFS. Toute la checklist est OK (cadrage le plus long : 1,98 s ; phrase la plus longue : 8 mots).
- Concept : ton reflet s'endort après toi. Le retournement final : la narratrice est le reflet.
- Voix : Julia (`mNu8EQcIlFZdOJs7yfhe`) avec le modèle **eleven_v4** et des consignes de jeu
  ([whispers], [sobbing], [panicked]…). Les consignes ne sont pas dans le scénario.
  Voix accélérée ×1,12 par `vitesse_voix`. 17 voix (flow `xomQVfUptMBYCaAHFsRJ`), ≈ 1 000 crédits.
- ⚠️ **Crédits ElevenLabs du plan gratuit presque épuisés** : la recharge est vers le 27/12/2026.
- Nouveaux éléments réutilisables :
  - `vitesse_voix` (épisode ou plan) : atempo, avec les silences de début et de fin coupés
  - reflet :
    - `reflet_retard` (secondes)
    - `action_reflet`, `position_reflet`, `orientation_reflet`
    - `expression_reflet` existait déjà
  - `lumiere: {"allume": "x%"}` (plafonnier qui s'allume)
  - sons `coups_vitre` et `interrupteur`
  - format de pastille `heure` (hh:mm)
- Leçon : dans `chambre_ado`, la caméra ne peut pas filmer de face un personnage collé au miroir, car elle passe derrière le mur.
  Il faut placer le personnage en [-0.4, 3.2] et utiliser `position_reflet: "devant_miroir"`.

---

## 11. Épisode 07 « Les Chaussettes » (28/11/2026)

- ✅ **Final poussé** (`dd528c2`) : `output/ep07-les-chaussettes/ep07-les-chaussettes.mp4`, 1080×1920, 75,8 s, 34 Mo, -14,2 LUFS.
  Toute la checklist est OK (cadrage le plus long : 1,93 s ; phrase la plus longue : 10 mots).
- **Contexte** : TikTok a jugé l'ép. 06 « Le Reflet » inéligible au fil Pour toi.
  Cause probable : la peur et une enfant en détresse (pleurs, sourire figé, seule la nuit).
- **Choix pour l'ép. 07** : mystère drôle, tout public, avec des adultes.
  Pas de peur, pas de pleurs, pas de visage inquiétant ; la fin est joyeuse.
- **Conseils de publication donnés à l'utilisateur** :
  - activer « Contenu généré par l'IA » ;
  - éviter les hashtags #horreur et #creepy.
- Voix : Piper gratuite `fr_FR-upmc-medium`, locuteur 1 (« Pierre »), length_scale 0.95, vitesse_voix 1.08.
  Les crédits ElevenLabs sont épuisés jusqu'au ~27/12.
- Nouveaux éléments réutilisables :
  - `voix_off: {"moteur": "piper", "modele", "locuteur", "length_scale"}` ; les MP3 sont écrits dans `voix/`
  - `rue.lampadaires: "chaussettes" | "chaussettes_une_par_une"`
  - ancres `lampadaire_avant_droit` et `lampadaire_avant_gauche`
  - `rue.numeros: true`, qui ajoute la plaque « N° 12 » et l'ancre `lampadaire_12`
  - expression imposée à la foule : `foule.expression`
  - `setup.sh` installe les voix Piper tom, upmc et siwis

---

## 12. Épisode 08 « La Copie 31 » (28/11/2026)

- ✅ **Final poussé** (`058b25c`) : `output/ep08-la-copie-31/ep08-la-copie-31.mp4`, 1080×1920, 76,2 s, 21,7 Mo, -14,2 LUFS.
  Toute la checklist est OK.
- Frisson « tout public » :
  - un seul personnage, un adulte (le prof) ;
  - pas d'enfant, pas de pleurs, pas de visage inquiétant, pas de violence ;
  - la fin rassure.
- Voix Piper `fr_FR-upmc-medium`, locuteur 1, length_scale 1.0, vitesse 1.04.
- Nouveaux éléments réutilisables :
  - tableau qui s'écrit tout seul : `textes_decor` du tableau avec `"ecrit": {"debut", "fin"}`
  - `lumiere: {"clignote": "x%", "clignote_fin": "y%"}`
  - `classe: {"chaise_recule": "x%"}`, avec l'ancre `chaise_premier_rang`
  - sons `neon`, `craie` et `raclement`
- Leçon : dans `salle_classe`, éviter `contre_plongee` sur le prof derrière son bureau, car l'image sort noire.

---

## 13. Épisode 09 « Neuf étages » (02/12/2026)

- ✅ **Final poussé** (`71fcadd`) : `output/ep09-neuf-etages/ep09-neuf-etages.mp4`, 1080×1920, 79,6 s, 22,4 Mo, -14,2 LUFS.
  Toute la checklist est OK.
- Histoire d'amour pudique dans une cité, montrée avec respect et sans clichés.
- Personnages : Lina (19 ans) et Samy (20 ans), deux jeunes adultes.
- Voix Piper `fr_FR-upmc-medium`, locuteur 0 (« Jessica »).
- Rendu final interrompu deux fois (limite des 2 h, puis redémarrage du conteneur) ; il a repris depuis le cache sans perte.
- Nouveaux éléments réutilisables :
  - **décor `cite`** :
    - deux tours A et B face à face ;
    - fenêtres ouvertes `fenetre_samy` (A, 8e), `fenetre_lina` (B, 9e) et `fenetre_mamie` (A, 1er) ;
    - cartons tenus aux fenêtres : `"cite": {"carton_samy", "carton_lina"}` ;
    - cage d'escalier du B : `"cite": {"escalier": {"monte": [t0, t1, étage], "descend": [...], "deja": [...]}}` ;
    - épicerie, city-stade, banc, panneau « ASCENSEUR EN PANNE ».
  - **décor `palier`** : 5e étage, escaliers, porte 51, ancres `palier_gauche` et `palier_droite`.
  - **personnages en étage** : `World.altitudes` place un personnage à l'altitude de son ancre.
  - **personnages** : `lina`, `samy` ; figurants `mamie_fenetre` et `epicier`.

---

## 14. Épisode 10 « Le cœur du B » (03/12/2026)

- ✅ **Final poussé** (`5f1af19`) : `output/ep10-le-coeur-du-b/ep10-le-coeur-du-b.mp4`, 1080×1920, 76,3 s, 27,6 Mo, -14,2 LUFS.
  Toute la checklist est OK.
- Suite de l'ép. 09 : premier rendez-vous de Samy et Lina sur le toit, avec l'aide de tout le quartier.
- **Nouvelle voix gratuite : Kokoro-82M**.
  - modèle ONNX dans `.models/kokoro`, voix `ff_siwis`, paquet `kokoro-onnx`, installation par `setup.sh` ;
  - plus fluide que Piper ;
  - dans le scénario : `"voix_off": {"moteur": "kokoro", "voix": "ff_siwis", "vitesse_kokoro": 0.95}`.
- Nouveaux éléments réutilisables :
  - `cite.fenetres_b` : `{"etat": "coeur"}` ou `{"eteint": "x%", "allume": [t0, t1]}` (cœur rose qui s'allume fenêtre par fenêtre) ;
  - `cite.toit: true` : toit-terrasse du A avec guirlandes, nappe et coussins ;
    - ancres `toit_samy`, `toit_lina`, `porte_toit` et `pique_nique` ;
    - sièges de type `coussin` ;
  - `World.vues` : points de vue fixes (caméra, cible, focale) pour une ancre, utiles quand la caméra automatique entrerait dans un bâtiment ;
  - objets tenus : `"objet": "cagette"` ou `"nappe"`.
- Ménage disque : suppression des caches de rendu des épisodes terminés (environ 48 Go, régénérables).

---

## 15. Épisode 11 « Le dernier carton » (03/12/2026)

- ✅ **Final poussé** (`bf0cd9d`) : `output/ep11-le-dernier-carton/ep11-le-dernier-carton.mp4`, 1080×1920, 79,5 s, 27,6 Mo, -14,2 LUFS.
  Toute la checklist est OK.
- Suite des ép. 09 et 10 : Lina part étudier à Marseille. Retournement : Samy est au fond du bus avec un carton.
- Voix Kokoro `ff_siwis`, vitesse 0.95.
- Nouveaux éléments réutilisables :
  - **dans la cité** :
    - abribus « BUS 9 », toujours présent (ancres `arret_bus` et `abribus`, avec une vue fixe) ;
    - `"cite": {"bus": {"arrive": [t0, t1], "part": [t0, t1]}}` : bus qui arrive puis repart (ancre et vue `bus`) ;
    - `"volet_samy": true` : fenêtre de Samy fermée.
  - **décor `bus`** (intérieur) :
    - rangées de sièges face caméra, banquette du fond, néons ;
    - paysage qui défile (`"bus_int": {"vitesse": 6}`) et carton au fond (`"bus_int": {"carton": "..."}`) ;
    - ancres `siege_lina`, `siege_voisin`, `siege_fond`, `carton_fond` et `fenetre_gauche`.
  - objets tenus : `"objet": "valise"` ou `"lettre"`.
  - mamie à la fenêtre : coiffure « courte » et pas de `regarde: camera`, sinon le visage est caché.

---

## 16. Épisode 12 « La mer » (05/12/2026)

- ✅ **Final poussé** (`663bc17`) : `output/ep12-la-mer/ep12-la-mer.mp4`, 1080×1920, 76,4 s, 26,2 Mo, -14,2 LUFS.
  Toute la checklist est OK.
- Suite de l'ép. 11 : à Marseille, Samy (boulanger) et Lina (élève infirmière) ne se voient plus.
  Croissants à 6 h devant l'hôpital, puis le premier lever de soleil sur la mer pour Samy.
- Voix Kokoro `ff_siwis`, vitesse 0.95.
- Nouveaux éléments réutilisables :
  - **décor `mer`** : port au lever du soleil, vagues animées, bateaux qui tanguent, phare, jetée.
    - ancres `bout_jetee_g` et `bout_jetee_d` ;
    - vues fixes `soleil` et `de_dos`.
  - **décor `boulangerie`** : four qui rougeoie, baguettes, plan de travail, horloge paramétrable.
  - **ambiances** : `aube_mer` et `nuit_boulangerie`.
  - **personnages** : `samy_boulanger` et `lina_infirmiere`.
  - **objets** :
    - `"objet": "carton:TEXTE"` : carton écrit tenu à deux mains ;
    - `"sac_croissants"` ;
    - `"carte_postale"`.
- Leçon : un personnage qui tourne le dos à la caméra (orientation 180) avec `regarde: camera` donne des gros plans de dos.
  Dans ce cas, il ne faut pas mettre de `regarde`.

---

## 17. Épisode 13 « Merci Mamie » (07/12/2026)

- ✅ **Final poussé** (`f6ab5c3`) : `output/ep13-merci-mamie/ep13-merci-mamie.mp4`, 1080×1920, 79,1 s, 25,8 Mo, -14,1 LUFS.
  Toute la checklist est OK.
- Suite de l'ép. 12 : Samy et Lina reviennent à la cité pour le Nouvel An. Les fenêtres du B dessinent un cœur, avec deux cartons « MERCI » et « MAMIE ! ».
- **Nouvelle voix : XTTS-v2**, voix « Sofia Hellen ».
  - L'utilisateur a accepté la licence CPML : usage **non commercial uniquement**.
  - Elle tourne dans `/opt/xtts-venv`, installé par `scripts/setup_xtts.sh` ; modèle dans `.models/xtts`.
  - Outil `tools/xtts_say.py`.
  - Dans le scénario : `"voix_off": {"moteur": "xtts", "voix": "Sofia Hellen", "vitesse_xtts": 1.0}`.
  - 3 prises par phrase : je garde celle que whisper comprend le mieux, avec les silences de début et de fin coupés.
  - `voix.texte_tts` permet une orthographe « phonétique » optionnelle.
  - Mots difficiles pour XTTS : « neuvième », « s'est éteint », « une par une » en fin de phrase. Mieux vaut reformuler.
- Nouveaux éléments réutilisables :
  - `effets_ecran: ["feux_artifice"]` et le son `feux` ;
  - `"palier": {"cartons": true}`, avec les ancres `pile_cartons` et `devant_porte`.
- Compte à rebours au format `temps` : les valeurs sont en **minutes**, donc 360 s'affiche « 6:00 », soit 6 h 00.
