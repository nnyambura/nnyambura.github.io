"""Check generated links, images, headings, and source-to-page code preservation."""
from pathlib import Path
from urllib.parse import unquote
import json
from lxml import html as H
import build
ROOT=Path(__file__).parent
def normalize_newlines(text):
 return text.replace("\r\n", "\n").replace("\r", "\n")

checks=[]
for note in (ROOT/'content').glob('*/index.md'):
 info,text=build.metadata(note)
 if info.get('published') is not True:
  assert not (ROOT/'site/articles'/f'{note.parent.name}.html').exists()
  continue
 source=H.fragment_fromstring(build.render_markdown(text),create_parent='div')
 page=H.parse(str(ROOT/'site/articles'/f'{note.parent.name}.html'))
 a=source.xpath('.//pre');b=page.xpath('//pre');assert len(a)==len(b)
 for idx,(x,y) in enumerate(zip(a,b)):assert normalize_newlines(x.text_content())==normalize_newlines(y.text_content()),(note,idx)
 for link in page.xpath('//aside//a'):assert page.xpath('//*[@id=$id]',id=link.get('href')[1:])
 checks.append(f'{note.parent.name}: {len(a)} code blocks preserved; TOC anchors resolve')
 # Compare migrated content with original Medium terminal text.
 legacy=ROOT/'legacy'/f'{note.parent.name}.html'
 if legacy.exists():
  original=H.parse(str(legacy)).xpath('//section[@data-field="body"]//pre')
  assert len(original)==len(b)
  for idx,(x,y) in enumerate(zip(original,b)):
   for br in x.xpath('.//br'):br.tail='\n'+(br.tail or '');br.drop_tag()
   assert normalize_newlines(x.text_content()).strip('\n')==normalize_newlines(y.text_content()).strip('\n'),(note,'legacy',idx)
for file in (ROOT/'site').rglob('*.html'):
 doc=H.parse(str(file))
 for url in doc.xpath('//@href|//@src'):
  if not url or url.startswith(('http:','https:','mailto:','#','data:')):continue
  assert (file.parent/unquote(url.split('#')[0])).exists(),(file,url)
checks.extend(['All local links and image files resolve','Markdown code text is preserved after normalizing Windows/Unix line endings. Medium comparison permits leading/trailing blank-line normalization introduced by Markdown conversion.','Visual/mobile browser checks remain unavailable in this environment.'])
(ROOT/'test-results.json').write_text(json.dumps(checks,indent=2));print('\n'.join(checks))
