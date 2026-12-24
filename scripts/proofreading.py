"""Corrections to the reconciled text (proofreading/reconciled.md), each checked on the scan.

PROOFREADING: (PDF page, text as reconciled, text as printed). Each old text must occur exactly once on its page, and
the new keeps its count of lines (layout.py goes by line number).

These are words every reading got wrong the same way, so the vote could not see them, and the book's obvious
misprints (listed in proofreading/book-errors.md and in the note on the text).
"""

PROOFREADING = [
    # each chapter's first word, printed in capitals and small capitals, set as an ordinary word
    (11, "WEYBRIDGE, February", "Weybridge, February"),
    (36, "ALTHOUGH evolution", "Although evolution"),
    (40, "I т is not", "It is not"),
    (49, "I т is well", "It is well"),
    (115, "IT has been said", "It has been said"),
    (119, "CRYPTOMNESIA—the", "Cryptomnesia—the"),
    (133, "I т would seem", "It would seem"),
    (192, "I HAVE already", "I have already"),
    (273, "Ir remains now", "It remains now"),
    (322, "A GREAT Arab", "A great Arab"),
    (345, "IN the concept", "In the concept"),
    (359, "THE photographs", "The photographs"),
    # the Greek words, which no reading took as Greek (typed from the scan)
    (11, "(rAw s = again-f-yiveffti = production)", "(πάλιν = again + γένεσις = production)"),
    (22, "Gr. yv (i > M-Vi thought)", "Gr. γνώμη, thought)"),
    (156, "Gr. isrós = tissue", "Gr. ἱστός = tissue"),
    # quotation marks every reading misplaced or took for "*" or "•" (checked on the scan)
    (11, "‘Psychism, “Dynamo-psychism,’", "‘Psychism,’ ‘Dynamo-psychism,’"),
    (156, "* I. The fact", "‘1. The fact"),
    (156, "* 2. The operation", "‘2. The operation"),
    (11, "* Representation ‘in ordinary", "‘Representation’ in ordinary"),
    (21, "• (Quoted by Dastre.)", "(Quoted by Dastre.)"),
    (140, "epithet * morbid ‘", "epithet ‘morbid’"),
    (161, "• Psychic activity, ‘we are next taught, ‘is pro-", "‘Psychic activity,’ we are next taught, ‘is pro-"),
    (162, "sleep •", "sleep."),
    (197, "pseudo-idea. ‘In", "pseudo-idea.’ In"),
    (197, "fact, * nothingness", "fact, ‘nothingness"),
    (201, "• Everything, ‘says M. Bergson,’ comes", "‘Everything,’ says M. Bergson, ‘comes"),
    (208, "• vital surge ‘is evident", "‘vital surge’ is evident"),
    (245, "being •", "being."),
    (248, "* I think, therefore I am, ‘and to admit another—* I", "‘I think, therefore I am,’ and to admit another—‘I"),
    # the notes, set small and read worst: words every reading garbled (typed from the scan)
    (22, "‘Pythiatism: pertaining", "1 Pythiatism: pertaining"),
    (20, "L’Avenir des Etudes", "L’Avenir des Études"),
    (37, "Les TMories de revolution", "Les Théories de l’Évolution"),
    (42, "Gr. rd ivra., existing", "Gr. τὰ ὄντα, existing"),
    (45, "as’ vital. ‘Many", "as ‘vital.’ Many"),
    (55, "Cf. Blaringhern, Les Iransformations Brusques des Etres", "Cf. Blaringhem, Les Transformations Brusques des Êtres"),
    (60, "Gr. Urrds = tissue, \\ 6 < ris = solution", "Gr. ἱστός = tissue, λύσις = solution"),
    (84, "La Physiologic dite Super anormale", "La Physiologie dite Superanormale"),
    (107, "* HoefFding: ^ squisse", "1 Hoeffding: Ésquisse"),
    (116, "Dwelshauvers ‘L’Inconscient", "Dwelshauvers’ L’Inconscient"),
    (127, "Messrs Gumey,", "Messrs Gurney,"),
    (129, "Les Phinom ^ nes Primoniioires", "Les Phénomènes Prémonitoires"),
    (132, "the naind in", "the mind in"),
    (183, "* Korschinsky ^ Hiterogenise et Evolution, Contribution 4 la Th6orie", "1 Korschinsky: Hétérogenèse et Évolution, Contribution à la Théorie"),
    (183, "de rOrigine des Esp ^ ces", "de l’Origine des Espèces"),
    (300, "? Maeterlinck: L’Hôte", "2 Maeterlinck: L’Hôte"),
    (303, "Gr. irSXtrs again; 7A ‘e < r « = prodtictioii. Used “‘in", "Gr. πάλιν = again; γένεσις = production. Used in"),
    # a note's figure misread, where two notes share a line
    (162, "Monisme.’ Quoted", "Monisme. 2 Quoted"),
    (211, "‘Revue de Miiaphysique et de Morale, Nov. 191 1.", "3 Revue de Métaphysique et de Morale, Nov. 1911."),
    (211, "* Etudes, 20th Feb., 1917.", "4 Études, 20th Feb., 1917."),
    (102, "ideoplasticity: Instinct", "ideoplasticity. Instinct"),
    (199, "word’ liberty’ must", "word ‘liberty’ must"),
    (199, "introspection.\n• • • Liberty", "introspection.\n. . . Liberty"),
    (200, "the soul. ‘", "the soul.’"),
    (199, "» Le Roy; Ibid. ^ U Evolution Criatrice.", "1 Le Roy: Ibid. 2 L’Evolution Créatrice."),
]
CORRECTIONS_1927 = []
