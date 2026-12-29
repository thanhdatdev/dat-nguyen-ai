"""The pages About and Projects. src/pages.py writes them, together with the other pages."""
from pages import CHANNELS, PAGES, section, p, crumbs, head, top, end
from guides import rules

def project(r, slug, title, prop, text, facts, links):
    dl = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in facts)
    return f'''
    <section class="project" id="{slug}" aria-labelledby="{slug}-title">
      <div class="prop" data-prop="{prop}" aria-hidden="true"></div>
      <div>
        <h2 id="{slug}-title">{title}</h2>
        {text}
        <dl class="facts">{dl}</dl>
        <div class="actions">{links}</div>
      </div>
    </section>'''

def button(url, text, main=False): return f'<a class="button{" button-primary" if main else ""}" href="{url}">{text}</a>'
def projects():
    r, d, a = '../', CHANNELS['drawn-by-nobody'], CHANNELS['ai-knowledge']
    lede = 'Two channels, and the app I built to make their videos.'
    return head(r, 'projects/', 'Projects: Drawn by Nobody, AI Knowledge and HyperClip', lede, 'desk.jpg') + top(r, 'projects', True) + f'''
    {crumbs(r, ('Projects', None))}
    <header class="page-head">
      <h1>Projects</h1>
      <p class="lede">{lede}</p>
    </header>''' + project(r, 'drawn-by-nobody', f'<a href="../drawn-by-nobody/">{d["name"]}</a>', d['prop'],
        '<p>Three films so far: a fight, a composer with a pet starling, and a ghost. Drawing is free, so I can afford to throw half of it away and show you that half too.</p>',
        [('Language', 'English'), ('Drawings so far', '161'), ('Length', 'Five to seven minutes, with the whole film inside')],
        button('../drawn-by-nobody/', 'See the channel')) + project(r, 'ai-knowledge', f'<a href="../ai-knowledge/">{a["name"]}</a>', a['prop'],
        '<p>One small job at a time, for people at home. I try every step myself first, and I tell you which tries failed.</p>',
        [('Language', 'Videos in Vietnamese, pages in English'), ('Tools', 'ChatGPT, Claude and Gemini'), ('Length', 'Mostly 40 to 70 seconds')],
        button('../ai-knowledge/', 'See the channel')) + project(r, 'hyperclip', 'HyperClip', 'timeline',
        '<p>A video studio for the Mac. You describe a video and an assistant makes it, or you cut it yourself on a timeline. It shows the price before anything costs money, and your files stay on your computer.</p>'
        '<p>I built it with Claude, on top of the open-source <a href="https://github.com/OpenMontageInc/OpenMontage">OpenMontage</a> engine. OpenMontage didn’t make or endorse it.</p>',
        [('Status', 'Private. I use it for my own videos'), ('Started', 'December 2026'), ('What you can use', 'The guides, templates and prompts that came out of it')],
        button('../guides/', 'Read the guides')) + end(r)

def about():
    r = '../'
    lede = 'I’m Dat Nguyen. I make films with AI at home, and I show other people how to use it.'
    return head(r, 'about/', 'About Dat Nguyen', lede, 'desk.jpg') + top(r, 'about', True) + f'''
    {crumbs(r, ('About', None))}
    <header class="intro">
      <div>
        <h1>About</h1>
        <p class="lede">{lede}</p>
        <p>Both channels and the app I make them with began in the last days of December 2026. This is how that went.</p>
      </div>
      <div class="prop" data-prop="ride" aria-hidden="true"></div>
    </header>''' + section('week', 'The first week', '<dl class="rules days">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in (
        ('22 December 2026', 'The first version of <a href="../projects/#hyperclip">HyperClip</a>, the app that puts my videos together.'),
        ('24 December', 'The first three lessons go out: <a href="../ai-knowledge/#wrong">wrong but sure</a>, <a href="../ai-knowledge/#voice">the voice on the phone</a> and <a href="../ai-knowledge/#pdf">the PDF</a>.'),
        ('25 December', 'I ask for <a href="../drawn-by-nobody/43-second-anime/">an anime fight</a> in the middle of the night. It’s the first film on Drawn by Nobody.'),
        ('26 December', '<a href="../drawn-by-nobody/mozart-smiling/">Mozart</a> won’t stop smiling.'),
        ('27 December', 'A <a href="../ai-knowledge/game-without-code/">game</a> in the morning and a <a href="../drawn-by-nobody/banned-word/">ghost</a> at night.'),
        ('28 December', 'A <a href="../ai-knowledge/family-animals/">family</a> turns into an owl, a bulldog, a kitten and a rabbit.'))) + '</dl>') + section('work', 'How I work', rules(
        ('I show the mistakes', 'They teach more than the good drawings do.'),
        ('Free tools first', 'The drawings, voices and sound in my films cost nothing on top of the Claude plan I already pay for.'),
        ('I approve the words', 'A film gets my yes on its script before the drawing starts, and another on the finished cut before it goes out.'),
        ('Numbers come from the files', 'Drawings and hours are counted from what was saved on disk, never guessed.'),
        ('No borrowed characters', 'The people in my films are my own inventions or figures from history.'))) \
    + section('tools', 'What I use', rules(
        ('Claude', 'Writes scripts, instructions for the drawing model, and code.'),
        ('FLUX.2 klein', 'A free drawing model that runs on my own computer.'),
        ('A MacBook from 2020', 'Does all the drawing, one picture at a time.'),
        ('HyperClip', 'Puts the pictures, voices and sound together.'))) + '''
    <section class="part" aria-labelledby="questions">
      <h2 id="questions">Good to know</h2>
      <dl class="rules"><div><dt>Do I have to pay for anything?</dt><dd>Not to begin. The <a href="../ai-knowledge/animal-twin/">animal twin</a> and the <a href="../ai-knowledge/family-animals/">family photo</a> work with free accounts. For the game and the films I use a paid Claude account.</dd></div><div><dt>What computer do I need?</dt><dd>For the lessons, one with a browser. To draw at home the way I do, a Mac with an Apple chip. Mine is from 2020 and has 16 GB of memory.</dd></div><div><dt>I don’t speak Vietnamese. Is AI Knowledge for me?</dt><dd>Yes, if you read. The lessons are written out here in English, and so are the prompts.</dd></div><div><dt>May I use your prompts and files?</dt><dd>Yes. Copy them, change them and use them in your own work.</dd></div><div><dt>Can I download HyperClip?</dt><dd>No. I built it for my own videos. What I can share is <a href="../guides/">what I learned from it</a>.</dd></div></dl>
    </section>''' + end(r)
