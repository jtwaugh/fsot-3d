# The 20 words our grammars still get wrong

Written 2026-12-28. The search behind this is in [leftovers.md](leftovers.md).

We enter words from published descriptions of tone languages, write a grammar for each language, and check whether the grammar gives the tones the source prints. Across the first grammar we settled on for each data set, 20 forms still come out wrong: 11 in Copperbelt Bemba, 4 in Kinyarwanda and 5 in Tlingit.

They are not 20 separate problems. They come down to four questions, and the answers so far differ in quality:

| Forms | What goes wrong | Best account so far | What would settle it |
|---|---|---|---|
| Bemba, 11 | A high tone spreads one mora too far | A rule about long vowels (4 forms) and a rule about nouns (7) | A few more nouns |
| Kinyarwanda, 4 | We let a high tone cover three moras; the source has one | Three rules that fit equally well | One verb would rule out one or two of them; the last two may never be separated |
| Tlingit *tú*, 4 | The wrong half of the word is lowered | *Tú* is in the wrong word class, with one form left over | Rechecking one word |
| Tlingit *áa-náx̱*, 1 | Both halves are low, not one | An exception | A second word like it |

**Bemba is closest to an explanation.** Kinyarwanda needs data we don't have. *Áa-náx̱* may never be more than an exception.

## What counts as an explanation

A grammar here is a ranked list of constraints, such as "a high tone spreads" or "two high tones don't touch". When two constraints conflict, the higher one wins. The grammar sees a word as parallel rows: its tones, syllables, word edges and so on.

Any miss can be repaired by adding a row that marks the troublesome words. That is a list of exceptions in disguise. A repair starts to explain something when:

1. the new label could be given to a word **without looking at the tones we want to predict**;
2. it covers more than the words it was invented for;
3. it makes a prediction that new data could prove wrong.

Every repair below was found after seeing the misses. Fitting them is therefore a consistency check, not evidence. The third test is the one that matters.

**Notation.** An acute accent (*á*) is a high tone and a grave accent (*à*) a low one. Kinyarwanda marks only the highs. A *mora* is a beat: a short vowel has one, a long vowel two. An underlying form is what the word is built from, before the rules apply.

## Copperbelt Bemba: 11 forms, five words

In Bemba a high tone normally spreads to the right, and the last high of a word that ends its phrase spreads to the end. Five words hold back. In all 11 forms our grammar's only mistake is one extra high mora:

| Word | Forms | The source prints | Our grammar gives |
|---|---|---|---|
| *sáaná* "a lot" | BK13-24a, 24b | sáàná | sááná |
| *paanóonó* "a little" | BK13-30c, 30d | páànóònó | páànóónó |
| *mulámu* "brother-in-law" | BK13-31a, 31b, 31c, 33b | mú!lámù | mú!lámú |
| | KB15-20b | mùlámù | mùlámú |
| *Búupe*, a name | KB15-29b | Búúpè | Búúpé |
| *shínganga* "doctor" | KB15-29c | shííngáángà | shííngáángá |

The sources' own rules make the same mistake, and the sources do not comment on it.

Our first repair marked the exact mora in each word. It gets everything right and explains nothing, because the marks were read off the answers. Splitting the five words into two groups does better.

**The adverbs (4 forms) need no new label.** In *sáaná* and *paanóonó* the mora that stays low is the second half of a long vowel, with a high tone right after it. One constraint is enough: *a high tone does not spread to the second half of a long vowel if the next mora has a high of its own*. The data have 21 such moras and all 21 stay low, though our existing constraints already account for the other 17. High tones do spread up to a following high in other words, but there the mora between is a short syllable of its own.

**The nouns (7 forms) need one label.** No grammar we searched could fit them from the existing rows. The clearest reason is this pair, which has the same underlying tones and syllables:

| | Underlying | Printed | |
|---|---|---|---|
| *mulámu* | low high low | mú!lámù | noun |
| *mu-kúlu* "big" | low high low | mú!kúlú | adjective |

(The *!* is a slight drop in pitch between two highs. The first mora is high because the word before ends high.) The words differ in their part of speech. So label the nouns whose stem has a high tone of its own, and add: *at the end of an utterance, such a noun does not spread its high to its last mora*. With this and the rule for long vowels, the grammar gets **all 96 forms**, and our second, independent program agrees with its scoring.

This label passes the first test, since anyone can see from a gloss that "doctor" is a noun. It does less well on the second: at the end of an utterance it rests on three nouns, against one adjective. And we don't know *why* nouns would behave this way.

**What it would take.** Other nouns with a high tone early in the stem, at the end of an utterance. The accounts disagree about them:

| Account | A new noun of this shape | A new adjective of this shape |
|---|---|---|
| Nouns hold back | last mora low | last mora high |
| These three words are exceptions | last mora high | last mora high |
| *Mu-kúlu* is the exception | last mora low | last mora low |

Two or three of each would go a long way. For the adverbs, the test is any other word with a long vowel that is high on its first half and followed by a high.

## Kinyarwanda: 4 forms, one pattern

In these verbs, a high tone that belongs to the root moves left to the object markers. With three object markers it usually covers three moras. In four forms it covers one. Compare the verb "see" in two tenses:

| | Printed | High from the root covers |
|---|---|---|
| 10Hs-3 | nti ba ráa bi **há mú bón** er a | three moras |
| 19Hs-3, missed | ba aa bi **há** mu bon er aga | one mora |

The other three misses are 15s-3 "cultivate", 15l-3 "go" and 19Hl-3 "cook". Our first grammar spreads the high over three moras in all four. Reordering its constraints cannot help: no order gets both 10Hl-3 and 19Hl-3 right.

All four forms are in the two focused past tenses. That is the difficulty, because those tenses differ from the others in several ways at once. Each of these rules repairs all four forms and breaks none of the other 90:

- the high stays on one mora in verbs ending in ***-aga***;
- it stays on one mora if there are **three or more moras of suffixes**;
- it stays on one mora after the **tense markers *ára* and *aa***.

Out of 263 distinct ways we tried of marking the words, 13 work with a single constraint. Six of those don't count: they look for *mu* or *há* as printed, and the accent, or the lack of one, is part of the answer. The other seven are the rules above and close variants, such as counting the suffixes together with the object markers. Nothing is wrong with these rules. We just can't choose.

**Is a tie a problem?** All three rules are now listed grammars, and each gets all 94 forms. That is fine if we only want the tones. But a grammar also claims a *reason*, and at most one of these reasons need be right. The more rules fit, the less each fit tells us. Simplicity does not choose either: the *-aga* and suffix rules cost [about the same](economy.md). There are three kinds of tie:

1. **The rules agree on every possible word.** They are one rule written in different ways, and nothing is left to settle about the tones.
2. **They agree on our words but not on others.** This is an open question, and a new word could answer it.
3. **They differ only on words the language doesn't have.** No ordinary word could decide. Two speakers could carry different rules and never notice. Only indirect evidence is left: invented words, children's errors, or how related dialects changed.

**What it would take.** We wrote a script, `tools/rivals.py`, that builds verbs from the parts of ours, shortest first, and looks for one the rules disagree on.

*Suffix length against the other two is the second kind.* This present-tense verb would decide. It is our form 5H-2 with one more suffix, and it needs only two object markers:

| If the cause is | tu ra ki mu bon an ir a | the high covers |
|---|---|---|
| *-aga* | tu ra **kí mú bón** an ir a | three moras |
| three or more suffix moras | tu ra **kí** mu bon an ir a | one mora |
| the tense marker | tu ra **kí mú bón** an ir a | three moras |

It is the shortest of the 200 verbs we built, which run up to 14 moras, and 28 of the 200 separate the rules. No source gives it. We built it without applying sound changes, so a speaker may say it differently or reject it.

*-Aga against the tense marker looks like the third kind.* None of the 200 verbs separates them. In the tenses we have, when the root has a high, the verb ends in *-aga* exactly when it is a focused past, so the two rules always pick the same verbs. That argument covers verbs of any length, but nobody else has checked it. Separating them takes a tense outside our table. The shortest example we could build is *ba a ki mu bon aga* with a high root, and the source says that tense has no high on the root.

One caution. The source prints only the spoken forms, and we built the underlying forms from its tables. It is worth having a specialist check those before building on these four.

## Tlingit *tú* "inside": 4 forms, one stem

When a high stem meets a high suffix in Tlingit, one of them usually lowers. Which one depends on the stem. After a determiner such as *yá* "right here", the suffix lowers or nothing does. With a stem like *ká* "top", the stem lowers. *Tú* was entered with the second group, but it mostly acts like the first:

| Suffix | *yá* "right here" | *ká* "top" | *tú* "inside" |
|---|---|---|---|
| *-dé* "towards" | yáade | kaadé | **tóode** (missed) |
| *-náx̱* "through" | yáanáx̱ | kaanáx̱ | **tóonáx̱** (missed) |
| *-dáx̱* "from" | yáadáx̱ | kaadáx̱ | toodáx̱ |

The third miss from this source, the dictionary, is *tóog̱aa* "pleasing" (*tú-g̱áa*). It also keeps the stem high.

The simplest repair is to move *tú* to the first group. That fixes all three and adds no labels or constraints, but *toodáx̱*, which was right, becomes wrong. So the puzzle shrinks from three forms to one.

That one form is also where our sources disagree. The dictionary has *toodáx̱* "from inside". Crippen's grammar has *tóodax̱*, which is the fourth miss (51a). Moving *tú* fixes that one too, but Crippen also has *tuwú* "my insides" (5a), with the stem low. That form then becomes wrong, so nothing is gained there.

We can fit every *tú* form by treating *tú* as a class of its own, with a special case for *-dáx̱* in the dictionary. That is a class with one member, so it fails the second test.

**What it would take.**

- **Check "from inside" first.** Is it *toodáx̱*, *tóodax̱*, or both, depending on the speaker or dialect? If *tú* really belongs with *yá*, the dictionary should have *tóodáx̱*, with both halves high. Neither source prints that, so hearing it would be strong support.
- **Look for other stems that switch sides** depending on the suffix. If *tú* has company, its class is real. If not, it is an exception that speakers simply learn.

## Tlingit *áa-náx̱* "through it": 1 form

The dictionary prints *anax̱* (p. 16), with both halves low. Our grammar gives a low stem and a high suffix, as in the same word's other forms, *aadé* "towards it" and *aadáx̱* "from it". It lowers one of two clashing highs, and nothing pushes it to lower both.

A repair exists, but it needs a label for this one stem and two constraints added just for it. That is an exception with extra steps.

There is a hint of something better. The vowel is short here and long in *aadé* and *aadáx̱*. The dictionary also has short, toneless variants of two similar words, *-kanax̱* and *-yanax̱*. A short vowel is not enough by itself, since *áwu* "located at it" is short and keeps its high. Still, *anax̱* may be a worn-down form that speakers store whole, and not something the grammar builds.

**What it would take.** Show that shortening and losing the high go together: find out whether every shortened *-nax̱* word is low throughout, and whether a full form *aanáx̱* also exists. If so, the form belongs in a list of contractions and the grammar is right not to produce it.

## What to do next, in order

1. **Collect more Bemba nouns and adjectives.** This has the best chance of paying off: 11 of the 20 forms, a clear prediction, and only a few words needed. The two rules could go into the Bemba model now, labelled as untested, or wait for the new words.
2. **Check "from inside" in Tlingit.** It is one word, and the whole puzzle about *tú* in the dictionary now rests on it.
3. **Look for the Kinyarwanda verb** *tu ra ki mu bon an ir a*, or one like it, in another description or by asking a speaker. Until then, picking one of the three rules would be a guess.
4. **Leave *áa-náx̱* as a listed exception.**

If all of this went well, 11 Bemba and 4 Kinyarwanda forms would be explained. Some Tlingit forms would probably remain as words that speakers memorize, and a grammar that says so is more honest than one that hides them behind labels.

## How sure we are

- **"No grammar fits" is not a theorem.** It means none of the constraints we searched: every pattern over one or two neighbouring moras or syllables, added to the existing grammar, in any order. For Kinyarwanda the marks were searched with one-mora patterns only.
- **"Gets all the forms right" is exact for the entered data.** The Bemba and Tlingit winners were scored again by a second program, with no disagreements. The Kinyarwanda ones were checked by that second program alone.
- **The noun rule is new** and has had less checking than the rest. Which words are nouns was decided from the glosses, by us.

**Sources.** Bemba: Bickmore & Kula 2013 (BK13) and Kula & Bickmore 2015 (KB15). Kinyarwanda: Goldsmith & Mpiranya. Tlingit: Twitchell's dictionary (2018) and Crippen's draft grammar (2010). Links and page numbers are in `evidence/`.

To rerun the checks: `python3 lit/leftovers/verify.py` (about two minutes) and `python3 lit/leftovers/relabel.py`.
