"""Build a static portfolio from Markdown notes. Run: python build.py"""
from pathlib import Path
from string import Template
from datetime import date
from urllib.parse import unquote
import argparse, html, json, math, re, shutil
import yaml
from PIL import Image
import colorsys
from lxml import html as H
from markdown_it import MarkdownIt
from markdown_it.token import Token
from pygments import highlight
from pygments.lexers import get_lexer_by_name, TextLexer
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'site'
E = html.escape

def load_json(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))

def template(filename, **values):
    return Template((ROOT / 'templates' / filename).read_text(encoding='utf-8')).substitute(values)

def metadata(path):
    text = path.read_text(encoding='utf-8-sig')
    match = re.match(r'\A---\s*\n(.*?)\n---\s*\n', text, re.S)
    if not match:
        raise ValueError(f'{path}: add YAML properties between --- lines at the top.')
    info = yaml.safe_load(match.group(1))
    if not isinstance(info, dict):
        raise ValueError(f'{path}: properties must be a mapping.')
    return info, text[match.end():]

def image_url(source, note_dir, slug, section='articles'):
    # Copy only images actually referenced in a published article.
    source = unquote(source)
    if source.startswith(('http://', 'https://')):
        raise ValueError(f'{slug}: save the image locally before publishing: {source}')
    candidate = (note_dir / source).resolve()
    if not candidate.is_relative_to(note_dir.resolve()):
        raise ValueError(f'{slug}: keep images inside this article folder: {source}')
    if not candidate.is_file():
        matches = [p for p in note_dir.rglob(Path(source).name) if p.is_file()]
        if len(matches) != 1:
            raise ValueError(f'{slug}: missing or ambiguous image: {source}')
        candidate = matches[0]
    if candidate.suffix.lower() not in {'.png', '.jpg', '.jpeg', '.webp', '.gif'}:
        raise ValueError(f'{slug}: unsupported image file: {candidate.name}')
    relative = candidate.relative_to(note_dir.resolve())
    destination = OUT / 'assets' / section / slug / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(candidate, destination)
    return destination.relative_to(OUT).as_posix()

def accent_colour(path):
    """Pick the strongest colour from the middle of a machine logo.

    Only the centre is sampled because HTB logos share a difficulty-coloured
    ring around the edge. Returns a hex colour such as '#3fb6d0', or None.
    """
    img = Image.open(path).convert('RGB')
    w, h = img.size
    img = img.crop((w//4, h//4, w*3//4, h*3//4)).resize((48, 48))
    bins = {}  # hue bucket -> [weight, pixel count, r, g, b]
    for r, g, b in (img.getpixel((x, y)) for x in range(48) for y in range(48)):
        hue, sat, val = colorsys.rgb_to_hsv(r/255, g/255, b/255)
        if sat < .35 or val < .35:
            continue  # skip greys, whites and near-black
        entry = bins.setdefault(int(hue*12) % 12, [0, 0, 0, 0, 0])
        entry[0] += sat*val; entry[1] += 1; entry[2] += r; entry[3] += g; entry[4] += b
    if not bins:
        return None
    _, n, r, g, b = max(bins.values(), key=lambda e: e[0])
    hue, sat, val = colorsys.rgb_to_hsv(r/n/255, g/n/255, b/n/255)
    # Keep the hue, but make it bright enough to read on the dark theme.
    r, g, b = colorsys.hsv_to_rgb(hue, min(sat, .75), max(val, .8))
    return '#%02x%02x%02x' % (round(r*255), round(g*255), round(b*255))

def render_markdown(text):
    # Obsidian image embeds work inside ordinary Markdown, but are never
    # substituted within fenced code or inline code examples.
    md = MarkdownIt('commonmark', {'html': True}).enable('table')
    def obsidian_image(state, silent):
        match = re.match(r'!\[\[([^\]\n]+)\]\]', state.src[state.pos:])
        if not match:
            return False
        spec = match.group(1).split('|')
        filename = spec[0]
        if Path(filename).suffix.lower() not in {'.png','.jpg','.jpeg','.webp','.gif'}:
            raise ValueError(f'Only image embeds are supported, not ![[{filename}]].')
        if not silent:
            token = state.push('image', 'img', 0)
            token.attrs = {'src': filename, 'alt': ''}
            token.content = spec[1] if len(spec)>1 and not re.fullmatch(r'\d+(x\d+)?',spec[1]) else Path(filename).stem
            alt = Token('text', '', 0); alt.content = token.content; token.children = [alt]
        state.pos += len(match.group(0))
        return True
    md.inline.ruler.before('image', 'obsidian_image', obsidian_image)
    return md.render(text)

def article_body(note, info, text, section='articles'):
    slug = note.parent.name
    doc = H.fragment_fromstring(render_markdown(text), create_parent='div')
    for bad in doc.xpath('.//script|.//style|.//iframe|.//object|.//embed|.//form'):
        bad.drop_tree()
    for el in doc.iter():
        for key in list(el.attrib):
            if key.lower().startswith('on') or key == 'style': del el.attrib[key]
    for anchor in doc.xpath('.//a[@href]'):
        href = anchor.get('href')
        if href.lower().startswith(('javascript:', 'data:')): del anchor.attrib['href']
        anchor.set('rel', 'noopener noreferrer')
    for img in doc.xpath('.//img'):
        asset = image_url(img.get('src'), note.parent, slug, section)
        # The machine logo (same file as `cover`) gets its own, consistent styling.
        if info.get('cover') and Path(unquote(img.get('src'))).as_posix().lstrip('./') == Path(info['cover']).as_posix().lstrip('./'):
            img.set('class', 'cover-logo')
        img.set('src', '../' + asset); img.set('loading','lazy')
        if not img.get('alt'): img.set('alt', info['title'] + ' screenshot')
    # An image followed by a paragraph that is only a link (e.g. the HTB machine
    # page under its logo) becomes one centred figure with the link as caption.
    for para in doc.xpath('./p[count(*)=1 and img and normalize-space(text())=""]'):
        nxt = para.getnext()
        if nxt is not None and nxt.tag == 'p' and len(nxt) == 1 and nxt[0].tag == 'a' \
                and not (nxt.text or '').strip() and not (nxt[0].tail or '').strip():
            figure = H.Element('figure'); figure.append(para[0])
            caption = H.Element('figcaption'); figure.append(caption); caption.append(nxt[0])
            figure.tail = nxt.tail
            para.getparent().replace(para, figure); nxt.getparent().remove(nxt)
    headings = []
    for i, heading in enumerate(doc.xpath('.//h1|.//h2|.//h3|.//h4')):
        if heading.tag == 'h1': heading.tag = 'h2'
        ident = f'section-{i+1}'; heading.set('id', ident)
        headings.append((ident, heading.text_content(), heading.tag))
    for pre in doc.xpath('.//pre'):
        code = pre.text_content()
        element = pre.find('code')
        lang = (element.get('class','').replace('language-','').split(' ')[0] if element is not None else '') or 'text'
        try: lexer = get_lexer_by_name(lang, stripnl=False, ensurenl=False)
        except Exception: lexer = TextLexer(stripnl=False, ensurenl=False)
        colored = highlight(code, lexer, HtmlFormatter(nowrap=True))
        if not code.endswith('\n') and colored.endswith('\n'): colored = colored[:-1]
        block = H.fragment_fromstring(f'<div class="codewrap"><div class="codebar"><span>{E(lang.upper())}</span><button class="copy" type="button">Copy</button></div><pre class="highlight"><code>{colored}</code></pre></div>')
        block.tail = pre.tail; pre.getparent().replace(pre, block)
    toc = ''.join(f'<a class="toc-{tag}" href="#{i}">{E(t)}</a>' for i,t,tag in headings if tag in ('h2','h3'))
    return H.tostring(doc, encoding='unicode'), toc, max(1, math.ceil(len(doc.text_content().split())/220))

def build():
    parser = argparse.ArgumentParser()
    parser.add_argument('--site-url', default=None, help='Confirmed GitHub Pages base URL, supplied automatically in Actions')
    args = parser.parse_args()
    config = load_json('config.json'); home = load_json('homepage.json'); projects = load_json('projects.json')
    base = (args.site_url if args.site_url is not None else config.get('site_url','')).rstrip('/')
    name = E(config['display_name'])
    # Clean the generated folder so removed/unpublished articles cannot linger.
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(ROOT/'static', OUT)
    (OUT/'articles').mkdir(exist_ok=True)
    (OUT/'assets/highlight.css').write_text(HtmlFormatter(style='native').get_style_defs('.highlight'), encoding='utf-8')
    portrait = config.get('portrait','assets/gerald-njoroge.jpeg')
    if not (OUT/portrait).is_file(): raise ValueError('Portrait file does not exist: '+portrait)
    def page(title, description, body, prefix='', path='index.html'):
        canonical = f'<link rel="canonical" href="{E(base+"/"+path)}"><meta property="og:url" content="{E(base+"/"+path)}">' if base else ''
        return template('base.html',title=E(title),name=name,description=E(description),body=body,prefix=prefix,portrait_url=E(prefix+portrait),canonical=canonical,page_type='article' if prefix else 'website',year=date.today().year,contact=''.join(x for x in [f'<a href="mailto:{E(config["email"])}">{E(config["email"])}</a>' if config.get('email') else '', f'<a href="{E(config["linkedin_url"])}" rel="noopener noreferrer" target="_blank">LinkedIn</a>' if config.get('linkedin_url') else '']),linkedin=(f'<a class="social" href="{E(config["linkedin_url"])}" rel="noopener noreferrer" target="_blank">LinkedIn ↗</a>' if config.get('linkedin_url') else ''),projects_nav=f'<a href="{prefix}index.html#projects">Projects</a>' if projects else '')
    notes=[];seen=set();skipped=[]
    for note in sorted((ROOT/'content').glob('*/index.md')):
        info,text=metadata(note)
        if info.get('published') is not True: skipped.append(note.parent.name); continue
        slug=note.parent.name
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug): raise ValueError('Use a lowercase slug: '+slug)
        for field in ['title','date','summary','tags','platform','status','eligibility_source']:
            if not info.get(field): raise ValueError(f'{slug}: missing {field}')
        if not isinstance(info['tags'],list): raise ValueError(f'{slug}: tags must be a list')
        if info['status'] not in ['retired','publication-permitted']: raise ValueError(f'{slug}: confirm publication eligibility first')
        info['date']=date.fromisoformat(str(info['date']));notes.append((note,info,text))
    notes.sort(key=lambda n:n[1]['date'],reverse=True)
    cards=[];report=[]
    def status_label(info):
        # Shown after the platform name; only 'retired' is worth showing to readers.
        return ' / Retired' if info['status']=='retired' else ''
    for note,info,text in notes:
        slug=note.parent.name;content,toc,minutes=article_body(note,info,text)
        human_date=info['date'].strftime('%d %b %Y')
        body=template('article.html',platform=E(info['platform']),status=status_label(info),title=E(info['title']),summary=E(info['summary']),date=human_date,minutes=minutes,os=('· '+E(info['os'])) if info.get('os') else '',content=content,toc=toc)
        (OUT/'articles'/f'{slug}.html').write_text(page(info['title']+' | Walkthrough',info['summary'],body,'../','articles/'+slug+'.html'),encoding='utf-8')
        art=f'<span class="letter" aria-hidden="true">{E(slug[:2].upper())}</span>'
        accent=info.get('accent')
        if info.get('cover'):
            cover=image_url(info['cover'],note.parent,slug);art=f'<img src="{E(cover)}" alt="" loading="lazy">'
            if not accent: accent=accent_colour(OUT/cover)
        if accent and not re.fullmatch(r'#[0-9a-fA-F]{6}',str(accent)): raise ValueError(f'{slug}: accent must look like #3fb6d0')
        style=f' style="--card-accent:{accent}"' if accent else ''
        cards.append(template('card.html',slug=slug,style=style,title=E(info['title']),platform=E(info['platform']),status=status_label(info),summary=E(info['summary']),date=human_date,art=art,tags=''.join(f'<span class="tag">{E(str(t))}</span>' for t in info['tags']),tags_data=E('|'.join([info['platform']]+[str(t) for t in info['tags']])),search_data=E((info['title']+' '+info['platform']+' '+info['summary']+' '+' '.join(map(str,info['tags']))).lower())))
        report.append({'slug':slug,'images':len(H.fromstring(content).xpath('.//img')),'missing_image_notices':text.count('is missing from the available files'),'code_blocks':len(H.fromstring(content).xpath('.//pre'))})
    # ---- Collections: card pages built from <folder>/<slug>/index.md ----
    # Technical Documentation (documentation/) and Reflections (reflections/) share this code.
    def build_collection(folder, heading, intro, noun):
        items=[]
        for note in sorted((ROOT/folder).glob('*/index.md')):
            info,text=metadata(note)
            if info.get('published') is not True: skipped.append(folder+'/'+note.parent.name); continue
            slug=note.parent.name
            if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug): raise ValueError('Use a lowercase slug: '+slug)
            for field in ['title','date','summary']:
                if not info.get(field): raise ValueError(f'{folder}/{slug}: missing {field}')
            info['date']=date.fromisoformat(str(info['date'])); info.setdefault('tags',[])
            items.append((note,info,text))
        items.sort(key=lambda n:n[1]['date'],reverse=True)
        (OUT/folder).mkdir(exist_ok=True)
        cards=[]
        for note,info,text in items:
            slug=note.parent.name;content,toc,minutes=article_body(note,info,text,folder)
            human_date=info['date'].strftime('%d %b %Y')
            body=template('collection-page.html',folder=folder,heading=heading,title=E(info['title']),summary=E(info['summary']),date=human_date,minutes=minutes,content=content,toc=toc)
            (OUT/folder/f'{slug}.html').write_text(page(info['title']+' | '+heading,info['summary'],body,'../',folder+'/'+slug+'.html'),encoding='utf-8')
            art=f'<span class="letter" aria-hidden="true">{E(slug[:2].upper())}</span>';accent=info.get('accent')
            if info.get('cover'):
                cover=image_url(info['cover'],note.parent,slug,folder);art=f'<img class="doc-cover" src="{E(cover)}" alt="" loading="lazy">'
                if not accent: accent=accent_colour(OUT/cover)
            style=f' style="--card-accent:{accent}"' if accent else ''
            tags=[str(t) for t in info['tags']]
            cards.append(template('collection-card.html',folder=folder,slug=slug,style=style,title=E(info['title']),summary=E(info['summary']),date=human_date,minutes=minutes,art=art,tags=''.join(f'<span class="tag">{E(t)}</span>' for t in tags),tags_data=E('|'.join(tags)),search_data=E((info['title']+' '+info['summary']+' '+' '.join(tags)).lower())))
        n=len(cards)
        if cards:
            body=template('collection.html',heading=heading,intro=E(intro),noun=noun,count_text=f"{n} {noun}{'' if n==1 else 's'}",cards=''.join(cards))
        else:
            body=template('collection-empty.html',heading=heading,intro=E(intro))
        (OUT/f'{folder}.html').write_text(page(heading,intro,body,'',folder+'.html'),encoding='utf-8')
        return n
    docs=build_collection('documentation','Technical Documentation',home['docs_intro'],'guide')
    reflections=build_collection('reflections','Reflections',home['reflections_intro'],'piece')
    filters=''.join(f'<button class="filter" type="button" aria-pressed="{str(t=="All").lower()}">{E(t)}</button>' for t in ['All']+[t for t in home['filter_tags'] if any(t==n[1]['platform'] or t in map(str,n[1]['tags']) for n in notes)])
    projects_html=''
    if projects:
        entries=[]
        for project in projects:
            url=project['url']
            if not url.startswith(('https://','http://')): raise ValueError('Project URL must use HTTP(S)')
            entries.append(f'<article class="project-card"><h3><a href="{E(url)}">{E(project["title"])}</a></h3><p>{E(project["summary"])}</p><a href="{E(url)}">View project ↗</a></article>')
        projects_html='<section id="projects" class="projects"><h2>Projects</h2><div class="grid">'+''.join(entries)+'</div></section>'
    body=template('home.html',name=name,portrait_url=E(portrait),count=len(cards),cards=''.join(cards),filters=filters,projects=projects_html,about_paragraphs=''.join('<p>'+E(p)+'</p>' for p in home['about_paragraphs']),**{k:E(home[k]) for k in ['writeups_title','about_heading']})
    (OUT/'index.html').write_text(page('Cybersecurity portfolio',config['description'],body),encoding='utf-8')
    (OUT/'.nojekyll').touch()
    (ROOT/'build-report.json').write_text(json.dumps({'published':report,'skipped':skipped},indent=2),encoding='utf-8')
    print(f'Built {len(notes)} write-ups, {docs} documentation pages and {reflections} reflections; skipped {len(skipped)} drafts; {sum(r["images"] for r in report)} local article images.')

if __name__=='__main__': build()
