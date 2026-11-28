import tempfile, shutil, subprocess, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class BuilderTest(unittest.TestCase):
 def test_markdown_images_drafts_removal_and_projects(self):
  with tempfile.TemporaryDirectory() as tmp:
   r=Path(tmp)
   for name in ['build.py','config.json','homepage.json','projects.json']:shutil.copyfile(ROOT/name,r/name)
   for name in ['templates','static']:shutil.copytree(ROOT/name,r/name)
   article=r/'content/example';article.mkdir(parents=True)
   shutil.copyfile(ROOT/'static/assets/gerald-njoroge.jpeg',article/'Photo test.jpeg')
   header='---\ntitle: Example\ndate: "2026-11-27"\nsummary: A test article\ntags: [Linux]\nplatform: Lab\nstatus: publication-permitted\npublished: true\neligibility_source: Author-owned lab\n---\n'
   (article/'index.md').write_text(header+'## Findings\n![[Photo test.jpeg|300]]\n\n```powershell\nWrite-Host "![[do-not-change.png]]"\n```\n\n| A | B |\n|---|---|\n| 1 | 2 |\n')
   draft=r/'content/draft';draft.mkdir();(draft/'index.md').write_text('---\npublished: false\n---\nPrivate draft')
   def run():return subprocess.run([sys.executable,str(r/'build.py')],capture_output=True,text=True)
   result=run();self.assertEqual(result.returncode,0,result.stderr)
   page=(r/'site/articles/example.html').read_text();self.assertIn('assets/articles/example/Photo%20test.jpeg',page);self.assertIn('do-not-change.png',page);self.assertIn('<table>',page);self.assertNotIn('>Projects<',(r/'site/index.html').read_text());self.assertFalse((r/'site/articles/draft.html').exists())
   (r/'projects.json').write_text('[{"title":"My lab","summary":"Test project","url":"https://example.com"}]');result=run();self.assertEqual(result.returncode,0,result.stderr);self.assertIn('>Projects<',(r/'site/index.html').read_text())
   (article/'index.md').write_text('---\npublished: false\n---\nNow unpublished');result=run();self.assertEqual(result.returncode,0,result.stderr);self.assertFalse((r/'site/articles/example.html').exists());self.assertFalse((r/'site/assets/articles/example/Photo test.jpeg').exists())
   (article/'index.md').write_text(header+'![[missing.png]]');result=run();self.assertNotEqual(result.returncode,0);self.assertIn('missing or ambiguous image',result.stderr)
if __name__=='__main__':unittest.main()
