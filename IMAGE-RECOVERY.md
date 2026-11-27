# Screenshot recovery

Matched using the correct machine’s Obsidian note, the original Medium image dimensions, and visual inspection. A matching folder name alone was not sufficient: several unrelated buffer-overflow images were inside the Lame folder and were not used.

| Walkthrough | Restored screenshots | Still missing |
|---|---:|---|
| Jerry | 0 | Machine logo and 6 screenshots |
| Cicada | 0 | Machine logo |
| Lame | 3 | Machine logo |
| Orion | 11 | Machine logo, listening-services screenshot, Telnet-version screenshot |
| Cap | 0 | Machine logo and 7 screenshots |

## Exact matches

| Box | Article image position | Original attachment filename | New editable location |
|---|---:|---|---|
| Lame | 2 | Pasted image 20261020140054.png | `content/lame/images/image-02.png` |
| Lame | 3 | Pasted image 20261020140751.png | `content/lame/images/image-03.png` |
| Lame | 4 | Pasted image 20261020140822.png | `content/lame/images/image-04.png` |
| Orion | 2 | Pasted image 20261002152842.png | `content/orion/images/image-02.png` |
| Orion | 3 | Pasted image 20261002153145.png | `content/orion/images/image-03.png` |
| Orion | 4 | Pasted image 20261002153334.png | `content/orion/images/image-04.png` |
| Orion | 5 | Pasted image 20261002153451.png | `content/orion/images/image-05.png` |
| Orion | 6 | Pasted image 20261002162614.png | `content/orion/images/image-06.png` |
| Orion | 7 | Pasted image 20261002172055.png | `content/orion/images/image-07.png` |
| Orion | 8 | Pasted image 20261002173015.png | `content/orion/images/image-08.png` |
| Orion | 9 | Pasted image 20261002175302.png | `content/orion/images/image-09.png` |
| Orion | 10 | Pasted image 20261002180643.png | `content/orion/images/image-10.png` |
| Orion | 13 | Pasted image 20261002185231.png | `content/orion/images/image-13.png` |
| Orion | 14 | Pasted image 20261002185155.png | `content/orion/images/image-14.png` |

## Why the remaining images were not filled

`jerry.zip` contains a walkthrough Markdown note, Nmap output and a WAR payload, but no screenshot files. Its note refers to the following five absent files:

- `Pasted image 20261126102502.png`
- `Pasted image 20261126104148.png`
- `Pasted image 20261126105045.png`
- `Pasted image 20261126105440.png`
- `Pasted image 20261126105646.png`

The Jerry `Walkthrough.md` inside the RAR is empty. No matching Jerry screenshots were found among the extracted image files. The six Medium screenshot slots include one additional screenshot not referenced in the Jerry ZIP note.

The provided RAR contains 506 entries, including 406 PNG files. No Cap note or matching Cap screenshots were found. The five missing machine logos are absent too. The two missing Orion screenshots have original dimensions 1416×395 and 1437×290; the other Orion screenshots do not show equivalent evidence, so none was substituted.

Recovered Orion screenshots were stored in `EH/Weekly Challenge III/Attachments`, but they are explicitly linked from `Boxes/HTB/Orion.md`; their content and dimensions match the Orion article. This is why they were accepted despite the shared attachment location.

The WAR payload, other course notes, private drafts and unrelated challenge files were not added to the website package. The original uploads remain unchanged.

To restore a missing image later: copy the correct screenshot into that article’s `images/` folder, replace the missing-image paragraph in its `index.md` with `![Description](images/filename.png)`, rebuild, then commit and push that article folder.
