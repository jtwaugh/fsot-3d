# The 20 words our grammars got wrong

Written 2026-12-28 and updated the same day, after two Bemba rules were added and two Tlingit entries were changed. The search behind this is in [leftovers.md](leftovers.md).

We enter words from published descriptions of tone languages, write a grammar for each language, and check whether the grammar gives the tones the source prints. Across the first grammar we settled on for each data set, 20 forms came out wrong: 11 in Copperbelt Bemba, 4 in Kinyarwanda and 5 in Tlingit. The Tlingit 5 now come out right, but two other Tlingit forms are wrong instead, and the main Kinyarwanda grammar still misses its 4, though three rival versions fit them.

They are not 20 separate problems. They come down to four questions, and the answers so far differ in quality:

| Forms | What goes wrong | Best account so far | What would settle it |
|---|---|---|---|
| Bemba, 11 | A high tone spreads one mora too far | A rule about long vowels (4 forms) and a tentative rule about some nouns (7). Both are now in the grammar | More nouns |
| Kinyarwanda, 4 | We let a high tone cover three moras; the source has one | Three rules that fit equally well | One verb would rule out one or two of them; the last two may never be separated |
| Tlingit *tú*, 4 | The wrong half of the word is lowered | *Tú* belongs with the stems that stay high. A second dictionary agrees, and we have moved it | Mostly settled. Two forms are now missed instead: *toodáx̱*, which looks like a slip, and *tuwú*, which may be another word |
| Tlingit *áa-náx̱*, 1 | Both halves are low, not one | We had entered a short variant. The full form, now entered, is what our grammar gives | Settled, if the short variants are treated as contractions |

**The Tlingit words now have the best explanation**, because it comes from a source we had not used. The Bemba rules fit every form but rest on very few words. Kinyarwanda needs data we don't have.

## What counts as an explanation

A grammar here is a ranked list of constraints, such as "a high tone spreads" or "two high tones don't touch". When two constraints conflict, the higher one wins. The grammar sees a word as parallel rows: its tones, syllables, word edges and so on.

Any miss can be repaired by adding a row that marks the troublesome words. That is a list of exceptions in disguise. A repair starts to explain something when:

1. the new label could be given to a word **without looking at the tones we want to predict**;
2. it covers more than the words it was invented for;
3. it makes a prediction that new data could prove wrong.

Every repair below was thought of after seeing the misses. Fitting them is therefore a consistency check, not evidence. The third test is the one that matters.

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

(The *!* is a slight drop in pitch between two highs. The first mora is high because the word before ends high.) The words differ in their part of speech, so our first idea was that *nouns hold back*.

**That idea is wrong as stated.** Our list of nouns had left out *kafúndisha* "teacher", which spreads its high to the end like any verb (BK13-20a). With it on the list, no order of the rules fits. "Teacher" is built from the verb "teach", so we narrowed the label to nouns **not built from a verb**. The rule is now: *at the end of an utterance, such a noun does not spread its own high to its last mora*.

With this and the rule for long vowels, the grammar gets **all 96 forms**, and a second, independent program agrees. Both rules are in the Bemba grammar, and the noun rule is marked tentative there, for three reasons:

- It rests on three nouns that hold back: *mulámu*, *Búupe* and *shínganga*.
- "Not built from a verb" can be judged without looking at the tones, but we thought of it because of the tones, after a simpler label had failed.
- *Búupe* may itself come from a verb, "give". We have not checked. If it does, the label fails again.

We also don't know *why* these nouns would behave this way.

**Update, 2026-12-29: the rule fails its first new test.** We entered eleven more forms, and two end in a noun not built from a verb. *Búúpè* holds back again (KB15-26b), but that is a word we already had. *Éfíí-ntú* "things" (KB15-26a) spreads its high to the end, and the printed page confirms it. No order of the rules gets it together with "doctor" or with *Búúpè*. We entered it as a miss and did not narrow the label a second time. One difference may matter: the high of "things" is on its prefix, and the highs of the three nouns that hold back are on the stem. That is a guess, made after seeing the answer. The rest of this page describes the 96 forms we had on 2026-12-28.

**What it would take.** Other words with a high tone early in the stem, at the end of an utterance. The accounts disagree about them:

| Account | A new plain noun | A new noun built from a verb | A new adjective |
|---|---|---|---|
| Plain nouns hold back | last mora low | last mora high | last mora high |
| These three words are exceptions | last mora high | last mora high | last mora high |
| *Mu-kúlu* and *kafúndisha* are the exceptions | last mora low | last mora low | last mora low |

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

When a high stem meets a high suffix in Tlingit, one of them usually lowers. Which one depends on the stem. After a determiner such as *yá* "right here", the suffix lowers or nothing does. With a stem like *ká* "top", the stem lowers. We first entered *tú* with the second group, because the dictionary calls both relational bases, but it mostly acts like the first:

| Suffix | *yá* "right here" | *ká* "top" | *tú* "inside" |
|---|---|---|---|
| *-dé* "towards" | yáade | kaadé | **tóode** (was missed) |
| *-náx̱* "through" | yáanáx̱ | kaanáx̱ | **tóonáx̱** (was missed) |
| *-dáx̱* "from" | yáadáx̱ | kaadáx̱ | toodáx̱ |

The third miss from this source, Twitchell's dictionary, is *tóog̱aa* "pleasing" (*tú-g̱áa*). It also keeps the stem high.

Moving *tú* to the first group fixes all three, but *toodáx̱*, which was right, becomes wrong. If *tú* really belongs with *yá*, that word should be *tóodáx̱*, with both halves high. When we first wrote this, we had not seen that form in either source.

**We have now found it, in two places.** Edwards's *Dictionary of Tlingit* (2009), which we had not used before, has a table of these suffixes. It gives *tóodáx̱*, and there *tú* keeps its high before every suffix, while *á*, *ká* and *yá* "face" lower. Twitchell also prints *tóodáx̱* in other entries (pp. 111, 175, 188, 306 and 341). So *toodáx̱* on p. 224 is the odd one out, and may be a slip.

What this settles, and what it doesn't:

- *Tú* is a relational noun. We had not misread its word class. What was wrong was our assumption that all relational nouns lower.
- The group that lowers is a short list of words that speakers must learn. A second dictionary confirms the list, but it was drawn up from the tones, so it fails our first test. It doesn't explain why *ká* lowers and *tú* does not.
- It is not proof that *toodáx̱* is a mistake. Some speakers may say it.
- The two dictionaries may share sources, so they are not fully independent.

The fourth miss is from Crippen's grammar: *tóodax̱* "from inside" (51a). Moving *tú* fixes that one too, but Crippen also has *tuwú* "my insides" (5a), with the stem low, and that then becomes wrong. The two may not be the same word: Twitchell lists *toowú* "inner being, mind" separately from "inside" (p. 225). If so, 5a is no evidence about *tú* "inside".

**We have now moved *tú* to the group that stays high, in both sources.** The grammar's rules did not change. That fixes the four forms above and leaves two others, which we keep as printed:

- *toodáx̱* "from inside" (Twitchell, p. 224), where the grammar gives *tóodáx̱*, the form Edwards has.
- *tuwú* "my insides" (Crippen, 5a), where the grammar keeps the stem high.

## Tlingit *áa-náx̱* "through it": 1 form

The dictionary prints *anax̱* (p. 16), with both halves low, and that is what we first entered. Our grammar gives a low stem and a high suffix, *aanáx̱*, as in the same word's other forms, *aadé* "towards it" and *aadáx̱* "from it".

**That full form exists.** Twitchell prints *aanáx̱* on p. 33, next to *anax̱*, in the same expression for buttoning up a shirt. The other two stems that lower have the same pair:

| Stem | Full | Short |
|---|---|---|
| *á* "it" | aanáx̱ | anax̱ |
| *ká* "top" | kaanáx̱ | kanax̱ |
| *yá* "face" | yaanáx̱ | yanax̱ |

The short forms have a short vowel and no high tone. (Edwards's table also has all three short forms, but prints the full form of *yá* as *yáanáx̱*.) So *anax̱* is not a lone exception. We had entered the full form for *ká* and *yá* and the short one for *á*, and only the short one was missed. We now enter *aanáx̱*, and the grammar gets it right.

Our grammar still doesn't say how the short forms arise. They look like contractions that speakers store whole. The rule to test is that every shortened *-nax̱* word is low throughout.

## What to do next, in order

1. **Collect more Bemba nouns and adjectives**, and check where *Búupe* comes from. The noun rule makes a clear prediction, and only a few words are needed.
2. **Look for the Kinyarwanda verb** *tu ra ki mu bon an ir a*, or one like it, in another description or by asking a speaker. Until then, picking one of the three rules would be a guess.

## How sure we are

- **"No grammar fits" is not a theorem.** It means none of the constraints we searched: every pattern over one or two neighbouring moras or syllables, added to the existing grammar, in any order. For Kinyarwanda the marks were searched with one-mora patterns only.
- **"Gets all the forms right" is exact for the entered data.** The Bemba and Tlingit winners were scored again by a second program, with no disagreements. The Kinyarwanda ones were checked by that second program alone.
- **The noun label is ours.** We decided from the glosses and the printed word parts which nouns are not built from a verb. No specialist has checked it.
- **The Tlingit spellings** that matter here were read off the page images, except those on pp. 175, 188, 306 and 341, which were read from the extracted text.

**Sources.** Bemba: Bickmore & Kula 2013 (BK13) and Kula & Bickmore 2015 (KB15). Kinyarwanda: Goldsmith & Mpiranya. Tlingit: Twitchell's dictionary (2018), Crippen's draft grammar (2010), and Edwards's [*Dictionary of Tlingit*](https://sealaskaheritage.org/wp-content/uploads/2024/03/Tlingit_dictionary_web-1.pdf) (Sealaska Heritage Institute, 2009; Table 1, page 20 of the PDF). Other links and page numbers are in `evidence/`.

To rerun the checks: `python3 lit/leftovers/verify.py` (about two minutes) and `python3 lit/leftovers/relabel.py`.
