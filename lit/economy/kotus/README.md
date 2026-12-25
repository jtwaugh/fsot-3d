# The Kotus list of modern Finnish words

`kotus-sanalista_v1.xml`: version 1 of the word list of the Research Institute for the Languages of Finland (Kotus), published 2006-12-15. 94,110 entries, UTF-8. **Unaltered; keep it that way.**

- **Licence:** GNU LGPL, stated in the file's own header. The text is in `GNULGPL.txt`. It covers the files in this directory, not the rest of the repository.
- `sanalistan-kuvaus.txt` is Kotus's description, in Finnish. `kotus-sanalista.dtd` is the format.
- **Source:** [hugovk/everyfinnishword](https://github.com/hugovk/everyfinnishword/tree/master/kotus-sanalista_v1), fetched 2026-12-24. This is a copy, not a download from Kotus, whose site refused automated requests. Two other repositories, `juusomer/sananmuunnin` and `picada/Wordhunt`, hold the same bytes. A fourth, `GrammaticalFramework/gf-rgl`, has the same entries. Its header adds two lines asking that applications based on the list always include the original in readable form. This directory does that.
- SHA-256: `6e6350d55b1b47511e9a9e54543cee8454e016cfea51c24ec16891a8e3142a3e`

## Is it damaged?

No damage found on 2026-12-24.

- The XML parses, and its 94,110 entries match the number in the description.
- Every repeated word carries a homonym number.
- Final *-ä* is intact, unlike in Goldsmith's list: 117 words end in *-ssä* and 7 in bare *-ss*, 159 in *-stä* and 7 in *-st*, 534 in *-llä* and 3 in *-ll*.
- Only 30 neighbouring pairs are out of alphabetical order. All but one come from *w* sorted as *v*, accents, or a digit. The exception is *pienkustantamo* before *pieneläintunneli*, both good words.
- Every character is a letter, a hyphen, a space, an apostrophe or the digit 4 (*4H-kerho*).

These tests would miss a word that was wrong but well formed.
