"""Fiches personnages + liste des plans de l'épisode 1 « Dans mon village, chaque enfant a une étoile ».

Chaque prompt = STYLE + AMBIANCE (selon l'acte) + fiches des personnages présents + description du plan.
Les fiches sont répétées mot pour mot dans chaque prompt où le personnage apparaît.
`cue` = début de la phrase du script à laquelle l'image apparaît (synchronisée via les timestamps).
"""
import json, sys

STYLE = ("3D animated feature film style, stylized but highly detailed, soft volumetric lighting, "
         "cinematic composition, vertical 9:16 portrait frame, ultra sharp, high quality render. "
         "Absolutely no text, no letters, no words, no watermark, no signature.")

MOOD = {
    1: "Magical cozy fairy-tale mood: deep blue and violet night sky, twinkling golden stars, warm golden lantern light.",
    2: "Mood turning colder and uneasy: deep blue and violet night, fewer warm lights, cool moonlight, long soft shadows, still fairy-tale and child-friendly.",
    3: "Cold, mysterious, unsettling mood: icy blue and violet tones, warm lights almost gone, quiet suspense, still fairy-tale and child-friendly, never horror.",
}

CHARS = {
    "LINO": ("Lino: a 9-year-old boy with curly brown hair and warm brown eyes, wearing a bright mustard-yellow knitted scarf, "
             "a small golden star-shaped pendant on a cord around his neck, a dark navy wool sweater and brown trousers."),
    "MERE": ("Lino's mother: a gentle woman in her mid-thirties with a soft kind face, brown hair tied back in a low bun, "
             "wearing a long pale cream nightgown."),
    "GARDIENNE": ("The Star Keeper: a very old woman with a long silver braid reaching her waist, round wire-rimmed glasses, "
                  "wrapped in a large midnight-blue cape embroidered with small golden stars."),
    "DOUBLE": ("The double: a boy exactly identical to Lino (same 9-year-old face, same curly brown hair, same dark navy sweater, "
               "same golden star pendant) BUT his knitted scarf is ash-grey, not yellow, and his eyes hold a tiny cold glint of starlight."),
    "AMI": "Lino's best friend: a 9-year-old boy with short ginger hair, freckles, a red wool cap and a green coat.",
    "CHIEN": "Lino's dog: a small fluffy brown-and-white mixed-breed dog with floppy ears.",
    "CHAT": "The Star Keeper's cat: a sleek black cat with big round golden eyes.",
}

# (id, acte, plan, personnages, cue, description, indice)
SHOTS = [
 ("01", 1, "large", [], "Dans mon village… chaque enfant",
  "Vast night sky above snowy mountain peaks, full of twinkling golden stars, a thin crescent moon; just to the right of the moon a small star is flickering weakly. "
  "Far in the upper left of the sky, one tiny star is already dark and grey, a barely visible extinguished star among the bright ones.", "étoile éteinte n°2"),
 ("02", 1, "gros plan", [], "Et cette nuit… la mienne",
  "Close-up of the crescent moon and the small star just to its right, the star dimming, its golden light dissolving into faint sparkling wisps.", None),
 ("03", 1, "large", [], "Mon village s'appelle Hautelune",
  "Aerial wide view of Hautelune, a village perched on a mountainside at night: pointed slate roofs, winding cobblestone alleys, glowing golden lanterns, "
  "and at the very top an old stone observation tower with a brass dome.", None),
 ("04", 1, "moyen", [], "Quand un bébé naît",
  "A narrow cobblestone alley of Hautelune at night, golden lanterns hanging from wooden beams, warm glowing windows, a starry violet sky above the pointed roofs.", None),
 ("05", 1, "large", ["GARDIENNE", "CHAT"], "la Gardienne des Étoiles monte",
  "Low-angle wide shot inside the old observation tower: the Star Keeper climbs a spiral stone staircase holding a small brass lantern, her cat trotting behind her, starlight through narrow windows.", None),
 ("06", 1, "moyen", ["GARDIENNE"], "et elle allume une étoile",
  "On the tower's open balcony, the Star Keeper raises both hands toward the sky; a tiny golden spark rises from her palms into the night. Far below, one cozy window glows where a baby has just been born.", None),
 ("07", 1, "gros plan", ["GARDIENNE"], "rien que pour lui",
  "Close-up of the Star Keeper's wrinkled kind face, lit from below by a tiny golden star of light floating between her cupped hands, a tender smile, reflections in her round glasses.", None),
 ("08", 1, "large", [], "Chaque soir, avant de dormir",
  "Wide view of a row of village houses at night, several small children in pyjamas leaning at glowing windows waving up at the stars, lanterns along the street.", None),
 ("09", 1, "gros plan", [], "on dit bonne nuit à notre étoile",
  "Close-up of two small children (a girl with braids and a little boy) at a wooden windowsill, eyes closed, softly blowing a goodnight toward the sky, warm candlelight.", None),
 ("10", 1, "moyen", ["LINO"], "La mienne, c'est la petite",
  "Lino stands at his bedroom window, smiling, pointing up at the crescent moon and the small golden star just to its right.", None),
 ("11", 1, "gros plan", ["LINO"], "juste à droite de la lune",
  "Close-up of Lino's face looking up in wonder, the tiny star reflected in his eyes, one hand holding his golden star pendant.", None),
 ("12", 1, "moyen", ["LINO", "MERE"], "Les grands nous l'ont toujours promis",
  "Cozy bedroom: Lino's mother tucks Lino into bed, smiling, the window behind them showing the moon and his small star.", None),
 ("13", 1, "gros plan", ["LINO", "MERE"], "une étoile, ça ne s'éteint jamais",
  "Close-up of the mother's hand gently closing Lino's small hand around his glowing golden star pendant, warm light.", None),
 ("14", 2, "large", ["LINO"], "Hier soir, je me suis penché",
  "Exterior wide shot of Lino's small stone house at night, Lino leaning out of the upstairs window, tiny under the immense starry sky.", None),
 ("15", 2, "gros plan", ["LINO"], "J'ai dit bonne nuit",
  "Close-up from outside: Lino leaning on the windowsill, chin on his arms, whispering goodnight to the sky, moonlight on his face.", None),
 ("16", 2, "gros plan", [], "Elle a clignoté",
  "Close-up of the small star to the right of the crescent moon, flickering unsteadily, its glow trembling.", None),
 ("17", 2, "gros plan", ["LINO"], "Une fois. Deux fois",
  "Close-up of Lino's worried face at the window, eyes wide, a flickering pale light on his face.", None),
 ("18", 2, "large", [], "Et elle s'est éteinte",
  "The night sky with the crescent moon; just to its right there is now only an empty dark patch of sky where a star used to be. Cold and silent.", None),
 ("19", 2, "large", ["LINO"], "J'ai couru dans la chambre",
  "Lino running barefoot down a dark wooden hallway, streaks of cold moonlight from windows, his yellow scarf flying.", None),
 ("20", 2, "moyen", ["LINO", "MERE"], "Je l'ai réveillée",
  "Lino at his mother's bedside shaking her shoulder; she is waking up in bed, blinking, a candle on the nightstand.", None),
 ("21", 2, "gros plan", ["LINO"], "Maman, mon étoile",
  "Close-up of Lino pleading, tears in his eyes, mouth open as if calling out, pendant visible.", None),
 ("22", 2, "gros plan", ["MERE"], "Elle m'a regardé",
  "Close-up of the mother sitting up in bed, looking straight ahead with a blank, puzzled, distant expression, as if seeing a stranger; cold blue light.", None),
 ("23", 2, "moyen", ["LINO", "MERE"], "Qui es-tu",
  "Over-the-shoulder shot from behind the mother: she draws her blanket back, wary; Lino stands small and lost in the doorway, cold blue moonlight.", None),
 ("24", 2, "large", ["LINO"], "Je suis sorti dans la rue",
  "Lino alone in an empty cobblestone street at night, lanterns dimmer than before. Far in the background, at the very end of the alley, a tiny silhouette of a boy with an ash-grey scarf is disappearing around a corner, barely noticeable.", "écharpe grise au fond de la rue"),
 ("25", 2, "moyen", ["LINO", "AMI"], "Mon meilleur ami est passé",
  "Lino reaching out a hand toward his best friend, who walks past him looking straight through him as if he were invisible.", None),
 ("26", 2, "gros plan", ["LINO", "CHIEN"], "Même mon chien a grogné",
  "Close-up of Lino's dog with ears back, lips slightly lifted in a wary growl (not scary), Lino's hand frozen mid-air in the foreground.", None),
 ("27", 2, "large", ["LINO"], "Alors j'ai couru jusqu'à la tour",
  "Lino running up long winding stone steps through the village toward the old observation tower at the summit, the tower dark against the violet sky.", None),
 ("28", 3, "large", ["LINO", "GARDIENNE", "CHAT"], "Elle m'attendait",
  "Low-angle view up a spiral stone staircase: the Star Keeper stands at the top holding a lantern, waiting calmly; her black cat sits at her feet staring intensely down at Lino, who is small at the bottom of the stairs.", "le chat fixe Lino"),
 ("29", 3, "gros plan", ["GARDIENNE"], "Elle n'avait pas l'air surprise",
  "Close-up of the Star Keeper's calm, knowing face, candlelight reflected in her round glasses, not surprised at all.", None),
 ("30", 3, "moyen", ["GARDIENNE"], "Elle a ouvert un immense livre",
  "The Star Keeper opening an enormous ancient leather book on a wooden lectern; the pages are filled with rows of tiny illegible golden handwriting-like marks, glowing softly.", None),
 ("31", 3, "gros plan", [], "Et j'ai vu le mien",
  "Extreme close-up of an old parchment page: the handwritten name \"Lino\" in elegant golden ink, its last letters crumbling into floating golden dust. The name \"Lino\" is the only readable word.", None),
 ("32", 3, "gros plan", ["LINO"], "qui s'effaçait",
  "Close-up of Lino staring down at the book in shock, golden dust floating in front of his face.", None),
 ("33", 3, "moyen", ["LINO", "GARDIENNE"], "Tu as jusqu'au lever du soleil",
  "The Star Keeper leans toward Lino, one finger raised, speaking gravely; Lino looks up at her, in the candlelit tower room.", None),
 ("34", 3, "large", ["LINO", "GARDIENNE", "CHAT"], "Puis elle m'a fait regarder",
  "Inside the observatory dome: a huge brass telescope pointed through the open roof slit at the night sky, Lino on tiptoe looking into the eyepiece, the Star Keeper beside him; on a shelf the black cat stares at Lino.", "le chat fixe Lino"),
 ("35", 3, "gros plan", [], "une nouvelle étoile venait de s'allumer",
  "View through a telescope eyepiece (circular vignette): the crescent moon, and just to its right a brand-new star igniting with a cold silver-white light.", None),
 ("36", 3, "large", [], "Et en bas, dans le village",
  "Steep top-down view from the top of the tower onto the sleeping village, pointed roofs and dim lanterns, one small house with a single lit upstairs window.", None),
 ("37", 3, "moyen", ["DOUBLE"], "il y avait un garçon",
  "Seen from outside, the double stands at Lino's bedroom window, a faint calm smile, a tiny cold glint of starlight in his eyes.", None),
 ("38", 3, "moyen", ["DOUBLE", "MERE"], "Et ma mère le serrait",
  "At the lit window, Lino's mother hugs the double tenderly, eyes closed; over her shoulder the double glances up toward the tower with starlit eyes.", None),
 ("39", 3, "gros plan", ["LINO"], "Quelqu'un a pris ma place",
  "Close-up of Lino at the telescope, a single tear on his cheek, cold blue light, his yellow scarf the only warm colour.", None),
 ("40", 3, "large", [], "Et il me reste jusqu'au lever",
  "Wide view of the mountain horizon with the very first faint pale glow of dawn appearing behind the peaks, the sky still deep violet, the village below.", None),
 ("41", 3, "gros plan", ["LINO"], "Est-ce que je cours chez moi",
  "Extreme close-up of Lino's golden star pendant in his trembling hand, its glow fading.", None),
 ("42", 3, "large", ["LINO"], "Dis-le-moi en commentaire",
  "From behind: Lino alone on the top balcony of the tower, small figure facing the immense cold violet sky; next to the moon, the empty spot where his star was. Final, unsettling, quiet.", None),
]

def prompt(s):
    sid, acte, plan, chars, cue, desc, _ = s
    style = STYLE if sid != "31" else STYLE.replace("Absolutely no text, no letters, no words,", "No other text than the name Lino,")
    parts = [style, MOOD[acte]]
    parts += [CHARS[c] for c in chars]
    parts.append(f"Shot ({ {'large':'wide shot','moyen':'medium shot','gros plan':'close-up'}[plan] }): {desc}")
    return " ".join(parts)

if __name__ == "__main__":
    out = [dict(id=s[0], acte=s[1], plan=s[2], personnages=s[3], cue=s[4], indice=s[6], prompt=prompt(s)) for s in SHOTS]
    json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    print(len(out), "plans")
