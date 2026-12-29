"""Writes the channel pages, the video pages and the guides. Run: python3 src/pages.py
The homepage, index.html, is edited by hand."""
import html, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://thanhdatdev.github.io/dat-nguyen-ai/'
V = re.search(r'page\.css\?v=(\d+)', (ROOT / 'index.html').read_text())[1]
CHECK = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>'
FAIL = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6m0-6 6 6"/></svg>'

CHANNELS = {
    'drawn-by-nobody': dict(
        name='Drawn by Nobody', prop='film', title='Drawn by Nobody: films made at home with AI',
        lede='Films made at home with AI, including the parts that broke. In English.',
        about='A free drawing model on my laptop makes the pictures and Claude writes its instructions. Each video shows the finished film and what went wrong on the way.',
        links=[('YouTube', 'https://www.youtube.com/@drawnbynobodyfilms'), ('Facebook', 'https://www.facebook.com/drawnbynobody')],
        pages=['banned-word', 'mozart-smiling', '43-second-anime'],
        more=[]),
    'ai-knowledge': dict(
        name='AI Knowledge', prop='steps', title='AI Knowledge: how to use AI, step by step',
        lede='How to use AI, step by step. In Vietnamese.',
        about='Each video does one thing with ChatGPT, Claude or Gemini and gives you the exact messages to send. The videos are in Vietnamese. The pages here are in English.',
        links=[('YouTube', 'https://www.youtube.com/@kienthucai_vn'), ('Facebook', 'https://www.facebook.com/kienthucaivn'), ('TikTok', 'https://www.tiktok.com/@kienthucai_vn')],
        pages=['family-animals', 'game-without-code', 'animal-twin'],
        more=[('LQKBs9NCbyk', 'Make a product ad from one photo', 'With Claude and Remotion. The flask in it is made up.'),
              ('hXxqH3TYwF0', 'Draw cartoon characters with Claude', 'Four steps from an empty computer to a film.')]),
}

def size(name):
    d = (ROOT / 'img' / f'{name}.webp').read_bytes()
    if d[12:16] == b'VP8X': return 1 + int.from_bytes(d[24:27], 'little'), 1 + int.from_bytes(d[27:30], 'little')
    if d[12:16] == b'VP8L':
        b = int.from_bytes(d[21:25], 'little'); return (b & 0x3FFF) + 1, (b >> 14 & 0x3FFF) + 1
    return int.from_bytes(d[26:28], 'little') & 0x3FFF, int.from_bytes(d[28:30], 'little') & 0x3FFF

def img(r, name, alt, lazy=True):
    w, h = size(name)
    return f'<img src="{r}img/{name}.webp" width="{w}" height="{h}" alt="{html.escape(alt)}"{" loading=lazy decoding=async" if lazy else ""}>'

def fig(name, alt, cap): return ('fig', name, alt, cap)
def figure(r, f): return f'<figure>{img(r, f[1], f[2])}<figcaption>{f[3]}</figcaption></figure>'
def shots(r, figs, kind=''): return f'<div class="shots {kind}">' + ''.join(figure(r, f) for f in figs) + '</div>'

def prompt(label, text):
    return f'''<div class="prompt" data-prompt>
          <div class="prompt-head"><h3>{label}</h3><button class="button copy" type="button" data-copy>{CHECK}<span>Copy</span></button></div>
          <p class="prompt-text" tabindex="-1">{html.escape(text)}</p>
          <div class="result" role="status">{FAIL}<p></p></div>
        </div>'''

def section(i, title, *body): return f'''
      <section class="part" aria-labelledby="{i}">
        <h2 id="{i}">{title}</h2>
        {"".join(body)}
      </section>'''
def p(*t): return '<div class="prose">' + ''.join(f'<p>{x}</p>' for x in t) + '</div>'
def steps(*s): return '<ol class="steps">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in s) + '</ol>'
def yt(v, t=0): return f'https://youtu.be/{v}' + (f'?t={t}' if t else '')

PAGES = {}
def page(slug, **k): PAGES[slug] = dict(slug=slug, **k)

page('43-second-anime', channel='drawn-by-nobody', video='tna-OOTtMkA', prop='flipbook', poster='desk', short='The 43-second anime',
     title='I made a 43-second anime with Claude', length='6:32', film=('Skip to the film', 284),
     desc='Three messages to Claude, a free drawing model and 38 drawings: how a 43-second anime was made in one night, and what broke.',
     card='Three messages, 38 drawings and one hand too many.',
     lede='I asked Claude for an anime fight at half past one in the morning. By five there was a finished film on my laptop. In the biggest kick the hero has three hands.',
     facts=[('Drawings', '38, with 30 in the film'), ('Time', 'About 3 hours 20 minutes'), ('Cost', '$0 on top of my Claude plan')],
     body=lambda r: section('messages', 'Three messages',
         p('That was my whole part. Claude wrote the story, the shots, every instruction for the drawing model and the code that moves things. The drawing model drew.'),
         steps(('Ask for the fight', 'I wanted two very famous cartoon characters fighting until they get knocked all the way to Mars. Claude wouldn’t draw those two, because they belong to somebody else. It made up a barefoot fighter with a rooster’s crest and a rival who is a rice cooker.'),
               ('Point to a project', 'I linked an open-source project that makes anime with paid services. The estimate came back at about seven dollars, fifteen at most.'),
               ('Ask for a free one', 'So I asked for a free model instead. FLUX.2 klein is a download of about five gigabytes and runs on my MacBook from 2020.')))
     + section('made', 'How the film was made',
         shots(r, [fig('anime-sheet', 'Character sheet of a fighter with a red crest: front view, side view and face', 'The fighter’s sheet. Every later drawing starts from it, so his face stays the same.'),
                   fig('anime-kick', 'The fighter kicking to the right on a plain grey background', 'For the fast parts he is drawn alone on grey, then cut out and placed on an empty street.')], 'wide-first'),
         p('No video model was used. Claude wrote a small program that slides the drawings around like paper cut-outs. The run is three drawings. Eight hits in three seconds come from eight drawings. The sound is code too: about a hundred lines that add up waves and noise.'))
     + section('broke', 'What broke',
         shots(r, [fig('anime-bald', 'Sheet of a pink rice cooker robot, with a bald man’s face with flowers on his skin beside it', 'Claude asked for “one large close-up of its face”. The model heard “face” and drew a man. He does have the right flowers.')], 'one'),
         shots(r, [fig('anime-glove-1', 'A rice cooker robot hanging from a spring with a glove in place of its eye', 'The glove was meant to fall alone. The instruction said whose it was, so the whole robot came.'),
                   fig('anime-glove-2', 'One giant boxing glove falling on a spring', 'Second try: leave the robot out and ask for one glove, “like a falling moon”.'),
                   fig('anime-hands', 'The final kick, with a fist, another fist and an open hand on the same fighter', 'Fist, fist, open hand. That makes three, and it’s in the finished film.')], 'tall'),
         p('The model never warns you. It hands over the bald man as calmly as the good ones. Now we count hands, legs and shoes on every drawing before it goes in.'))
     + section('try', 'Draw your own character',
         p('These two prompts come from my how-to video on <a href="https://youtu.be/hXxqH3TYwF0">drawing characters with Claude</a>, which is in Vietnamese. It uses the same drawing model. Replace the part in square brackets.'),
         prompt('The character sheet', 'Character design sheet of one original anime fighter on a plain light grey background, drawn three times full body, front view, side view, back view, plus one large close-up of the face on the right. [age, hair, eyes, clothes, one detail nobody else has]. Hand-drawn anime film style, clean dark ink lines, two-tone cel shading. No text.'),
         prompt('One pose, sent with the sheet', 'The character from the reference sheet in a flying side kick toward the right, seen from the side, on a completely flat plain light grey background, no ground, no shadow. Full body inside the frame. Hand-drawn anime film look. No text.')))

page('mozart-smiling', channel='drawn-by-nobody', video='Lf3HLghjvIs', prop='nine', poster='starling', short='Mozart won’t stop smiling',
     title='It took 9 drawings to stop Mozart smiling', length='7:10', film=('Skip to the film', 278),
     desc='Mozart reads that his father is dead, and the drawing model gives him a grin. Nine drawings, a bus in 1784 and what the model heard.',
     card='He reads that his father is dead, and grins.',
     lede='In one scene of this film, Mozart reads that his father is dead. The instruction said “mouth closed”. The model gave him a grin, and it took nine drawings to get rid of it, more or less.',
     facts=[('Drawings', '54, with 21 in the film'), ('Time', 'About 2 hours 45 minutes'), ('Cost', '$0 on top of my Claude plan')],
     body=lambda r: section('nine', 'The nine drawings',
         p('<strong>One to three.</strong> The instruction: “his head is bowed, eyes on the floor, mouth closed”.'),
         shots(r, [fig(f'mozart-grin-{i}', f'Mozart in a red coat holding the letter and smiling, try {i}', f'{i}') for i in (1, 2, 3)], 'strip'),
         p('<strong>Four to six.</strong> Claude wrote down everything a sad face does: eyes closed, “clear tears on his cheek”, the corners of the mouth pulled down. Now he’s laughing so hard that he’s crying.'),
         shots(r, [fig(f'mozart-tears-{i}', f'Mozart reading the letter with closed eyes and a smile, try {i + 3}', f'{i + 3}') for i in (1, 2, 3)], 'strip'),
         p('<strong>Seven to nine.</strong> Claude gave up on the mouth and asked for a hand pressed flat over it. In the middle one he has three arms. I picked the first.'),
         shots(r, [fig(f'mozart-hand-{i}', f'Mozart with a hand over his mouth, try {i + 6}', f'{i + 6}') for i in (1, 2, 3)], 'strip'))
     + section('why', 'Why he kept smiling',
         shots(r, [fig('mozart-sheet', 'Character sheet of young Mozart: smiling, laughing and surprised', 'Every drawing of Mozart starts from this sheet. On it he smiles, he laughs and he’s surprised. Nobody drew him sad. I think that’s where the trouble came from.')], 'one'))
     + section('heard', 'What the model heard',
         p('It hears every word and puts it somewhere.'),
         shots(r, [fig('mozart-bus', 'Mozart waves at a motor bus in a snowy old street', '“A dark travelling coach with two brown horses.” That’s a bus. It has a number plate and a tail light.'),
                   fig('mozart-switch', 'An old bird shop with a light switch by the door', '“The inside of a small bird shop in Vienna in 1784.” There’s a light switch by the door.'),
                   fig('mozart-candles', 'Mozart in the rain, with two figures behind him whose heads are flames', '“Two small candle flames and dark figures.” It combined them.'),
                   fig('mozart-door', 'A birdcage with a small wooden door standing inside it', '“Its little door standing open.” That is a door, and it’s open.')], 'two'))
     + section('true', 'What is true',
         p('In 1784 Mozart paid 34 kreuzer for a starling that could sing one of his own tunes with one wrong note. He copied the bird’s version into his expense book and wrote under it, “That was beautiful.” Three years later the bird died, and he gave it a funeral with a procession and a poem.',
           'The talk in the shop and the weather are made up. My sources are the articles on <a href="https://en.wikipedia.org/wiki/Mozart%27s_starling">Mozart’s starling</a> and <a href="https://en.wikipedia.org/wiki/Leopold_Mozart">his father</a>.')))

page('animal-twin', channel='ai-knowledge', video='9TCdxjaQ0A4', prop='coin', poster='husky', short='Your animal twin', tall=True,
     title='Ask ChatGPT which animal you look like', length='', film=None,
     desc='Send ChatGPT a photo of your face and it draws you next to the animal you look like. Three steps and the prompt to copy.',
     card='One photo, one prompt, two matching faces.',
     lede='Send one photo of your face. ChatGPT picks the animal that looks most like you and draws the two of you side by side, with the same expression.',
     facts=[('You need', 'ChatGPT and one clear photo'), ('Cost', 'Free, a few pictures a day'), ('Video', 'In Vietnamese')],
     body=lambda r: section('steps', 'Three steps',
         steps(('Send a clear photo', 'Your whole face should be easy to see.'), ('Choose Create image', 'It’s in the menu of the message box.'), ('Paste the prompt', 'It draws first, then tells you which animal it chose and why.')),
         prompt('The prompt', 'Look at the photo of my face: the shape of my eyes, the bridge of my nose, my hairstyle, my expression. Choose the ONE animal that looks most like me, then create a vertical picture of me sitting next to that animal. Keep my face exactly as it is. Give us both the same expression, both looking straight into the camera, with a plain background and soft light. After drawing, tell me in one sentence which animal it is and how it looks like me.'),
         p('I sent mine in Vietnamese. This is my translation.'))
     + section('results', 'What I got',
         p('I used two cartoon characters of mine. One is called Khoa the Night Owl. He didn’t get an owl.'),
         shots(r, [fig('twin-khoa', 'Khoa: a tired young man with black hair, glasses and headphones', 'Khoa, before'),
                   fig('twin-husky', 'Khoa next to a husky with the same glasses, headphones and tired look', 'It chose a husky, with the same glasses and the same tired face.'),
                   fig('twin-king', 'The Traffic Jam King: an angry man with a big moustache and a traffic cone on his head', 'The Traffic Jam King, before'),
                   fig('twin-eagle', 'The Traffic Jam King next to an eagle that also wears a traffic cone', 'An eagle. It got its own traffic cone.')], 'two')))

page('game-without-code', channel='ai-knowledge', video='MXv-AESKFJU', prop='ride', poster='alley', short='Your own game',
     title='Make a game without writing any code', length='8:27', film=None,
     desc='Three messages to Claude made a delivery game with potholes, carts and a chicken. Six questions to answer and the messages to copy.',
     card='Three messages, about four minutes, one chicken.',
     lede='A delivery rider dodges potholes, carts and a chicken in a narrow alley. I described the game to Claude in three messages and wrote no code.',
     facts=[('Messages', 'Three'), ('Claude’s working time', 'About four minutes in total'), ('I used', 'Claude Sonnet 5.6 on a paid account')],
     body=lambda r: section('six', 'Answer six questions first',
         p('Your first message is the answers, written one after another.'),
         '<ol class="questions"><li>Who are you in the game?</li><li>Where do you see it from?</li><li>What do you control it with?</li><li>When do you score?</li><li>When do you lose?</li><li>How does it get harder?</li></ol>')
     + section('messages', 'The three messages',
         p('I sent them in Vietnamese. These are my translations. Change the name, the character and the language to your own.'),
         prompt('1. Describe the game', 'Make me a game I can play right here in this chat. Name: Ti the Delivery Rider. The player is a delivery rider on a motorbike in an alley, seen from above, with three lanes. Press the left and right keys, or tap the left or right half of the screen, to change lanes. Dodge potholes, cargo carts and a chicken running across the road. Picking up a parcel scores 1 point. Three crashes and you lose. The longer you play, the faster it gets. When you lose, show the score and a Play again button. Text in Vietnamese, bright cartoon pictures.'),
         prompt('2. Play it, then ask for fixes', 'I tried it. Two things to fix. One: a cart comes at me as soon as I press Start, before I can dodge. Keep the road empty for the first three seconds, then start with few obstacles and add more over time, and always leave at least one lane open. Two: the game is too quiet. Play a ting when I pick up a parcel and a crash when I hit something, with a button to turn the sound off. Keep everything else the same.'),
         prompt('3. Put yourself in it, with two photos attached', 'Now put my character in the game. I’m sending two pictures: a smiling face and a shocked face. Show the smiling face in a round frame on the start screen. Show the shocked face at every crash and on the losing screen. The rider wears a purple shirt and a black helmet and carries a purple delivery box, to match the pictures. Lunar New Year is coming, so add a red envelope that appears now and then and is worth 5 points, and yellow blossoms along the road. Make it one HTML file with both pictures inside, so I can download it, open it in a browser and play without internet.'))
     + section('result', 'After the first message',
         shots(r, [fig('game-1', 'The game from above: a motorbike in the middle lane, a cart and potholes ahead', 'The first version. The cart is already coming.'),
                   fig('game-2', 'The game from above: a chicken runs beside the motorbike', 'The chicken, crossing.')], 'small'))
     + section('fixing', 'How to ask for a fix',
         steps(('What I see', 'Say what happens on the screen.'), ('What I want', 'Say what should happen instead.'), ('Keep the rest', 'End with “Keep everything else the same”, so it only changes what you asked for.'))))

page('banned-word', channel='drawn-by-nobody', video='Xl-AZ-6ouZg', prop='lantern', poster='ghost', short='The ghost with no face',
     title='I banned the word “face” and asked AI to draw a ghost', length='5:31', film=('Skip to the film', 196),
     desc='A ghost with no eyes, nose or mouth, and an instruction that may not use any of those words. Thirty tries allowed, and what each one taught.',
     card='Claude had to describe a faceless woman without the word.',
     lede='The woman in this ghost story turns round, and she has no eyes, no nose and no mouth. Claude had to explain that to the drawing model without writing any of those words, or “face”.',
     facts=[('Drawings', '69, with 31 in the film'), ('Time', 'About 2 hours 40 minutes'), ('Cost', '$0 on top of my Claude plan')],
     body=lambda r: section('rule', 'Why ban the word?',
         p('These models tend to draw whatever they read, so “no face” should give you a face. We tried it first, three drawings each way. With the word, two out of three were ghosts. Without it, none were, and one of them was two women.',
           'So the rule makes it harder. We kept it, and Claude got thirty tries. A small program reads every instruction before the model does. It goes by letters, so “surface” is banned too.'))
     + section('tries', 'Try after try',
         shots(r, [fig('ghost-1', 'A calm young woman in a lilac kimono with a complete face', '<strong>1.</strong> “Round and empty like the shell of an egg.” She isn’t.'),
                   fig('ghost-2', 'The same woman with a flat white oval instead of a face', '<strong>2.</strong> “The blank head of a shop mannequin.” It worked, and she looks like a shop mannequin.'),
                   fig('ghost-3', 'The same woman with a fringe, looking slightly annoyed', '<strong>3.</strong> The ghost’s Japanese name, noppera-bo. Now she’s slightly annoyed.'),
                   fig('ghost-4', 'The first woman again, her face replaced by smooth skin', '<strong>4.</strong> The egg again, but this time as a change to drawing number one.'),
                   fig('ghost-10', 'The woman with a complete face again', '<strong>10.</strong> A wooden doll “before anybody has painted it”. Somebody has painted it.'),
                   fig('ghost-13', 'The woman with a blank face and a third hand at her chin', '<strong>13.</strong> Completely blank. Count her arms.')], 'tall'),
         p('I picked number fourteen. You’ll meet her in the film.'))
     + section('order', 'Draw it first, then take it away',
         p('Number four taught us the most. The words were nearly the same as in number one, which had failed. The difference is that the model got its own finished drawing back and was asked for one change.',
           'You can’t order a woman without a face. You order a woman, and then you have it taken off. This is the instruction that did it. Send it together with the finished picture.'),
         prompt('One change to a finished drawing', 'Exactly the same picture, with one change: the front of her head is now blank. From the hairline down to the chin there is only smooth, even, pale skin with the same soft light on it, round and empty like the shell of an egg. Everything else stays identical: the black hair, the red comb, both ears, the outline of the head, the neck, the kimono, the light, the lantern, the lines and the background.'))
     + section('1850', 'Meanwhile, in 1850',
         shots(r, [fig('ghost-backpack', 'Sheet of an old man in a robe and quilted coat with a modern green backpack', 'The old merchant came with a hiking backpack.'),
                   fig('ghost-stall', 'Two noodle stalls side by side in a dark forest, each with a cook', 'He runs from the ghost all night, sees a man selling noodles, and opens a stall next door.')], 'two'))
     + section('story', 'Where the story comes from',
         p('It’s “Mujina”, from <a href="https://www.gutenberg.org/ebooks/1210">Kwaidan</a> by Lafcadio Hearn, 1904. In his version the old man cries out loud. The silence, the lantern he leaves behind and the crickets are made up.')))

page('family-animals', channel='ai-knowledge', video='vz2LoxxyZ9I', prop='sofa', poster='family-after', short='Your family as animals', tall=True,
     title='Turn a family photo into animals', length='', film=None,
     desc='Two messages to Gemini turn everyone in a family photo into an animal and keep the room, the seats and the clothes. Both prompts to copy.',
     card='Two messages to Gemini. Everyone keeps their seat.',
     lede='Gemini picks an animal for everyone in the picture, then draws the same photo again. The room, the seats and the clothes stay as they were.',
     facts=[('You need', 'Gemini and one photo with every face clear'), ('Cost', 'Worked on the free version'), ('Video', 'In Vietnamese')],
     body=lambda r: section('messages', 'Two messages, in one chat',
         p('Keep them apart. I put everything into one message twice, and both times Gemini asked me which animals I wanted.'),
         prompt('First, with the photo', 'This is a photo of my family. Just for fun: look at the shape of each face, the eyes and the smile, then choose the ONE animal each person looks most like. Don’t choose by their clothes, and don’t use an animal twice. Don’t draw yet. Go from left to right, one sentence for each person: which animal, and what is alike.'),
         prompt('Then, in the same chat', 'Now draw my photo again, but everyone has become the animal you just chose. Keep the room, the seats, the way they sit, the clothes and the expressions, so that we can still tell who is who.'),
         p('I sent mine in Vietnamese. These are translations. If nothing has come after a few minutes, reload the page and send the second message again. I had to do that once.'))
     + section('result', 'Before and after',
         p('This family isn’t real. They’re cartoon characters from my videos.'),
         shots(r, [fig('family-before', 'A cartoon family on a sofa: a grandfather, a father, a child in a frog coat and a mother in a white coat', 'Grandfather, father, Na and mother.'),
                   fig('family-after', 'The same sofa with an owl, a bulldog, a kitten in a frog coat and a rabbit', 'An owl, a bulldog, a kitten and a rabbit.')], 'two'))
     + section('clothes', 'Why “don’t choose by their clothes”',
         shots(r, [fig('family-frog', 'An earlier result with an owl, a bear, a frog in a frog coat and a cat', 'My first try. Na wears a frog coat, so she became a frog, and Gemini gave the coat as a reason. One more sentence in the message made her a kitten.')], 'one')))

def head(r, path, title, desc, image):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}img/{image}">
<meta name="theme-color" content="#F4F6F8">
<script>
document.documentElement.classList.add('js');
if (window.WebGL2RenderingContext && !(navigator.connection && navigator.connection.saveData)) document.documentElement.classList.add('can-3d');
</script>
<link rel="icon" href="{r}brand/icon-small.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{r}brand/apple-touch-icon.png">
<link rel="preload" href="{r}fonts/roboto-latin.woff2" as="font" type="font/woff2" crossorigin>
''' + '\n'.join(f'<link rel="stylesheet" href="{r}css/{c}.css?v={V}">' for c in ('fonts', 'tokens', 'components', 'page', 'inner')) + '\n</head>'

MENU = [('', 'Home'), ('about/', 'About'), ('projects/', 'Projects'), ('guides/', 'Guides')]

def top(r, current, here=False):
    now = 'projects' if current in CHANNELS else current
    state = ' aria-current="page"' if here and now == current else ' aria-current="true"'
    li = ''.join(f'<li><a href="{r}{s}"{state if s.strip("/") == now else ""}>{n}</a></li>' for s, n in MENU)
    c = CHANNELS.get(current)
    follow = f'<a class="button" href="{c["links"][0][1]}">Follow<span class="sr"> {c["name"]} on YouTube</span></a>' if c else ''
    return f'''
<body>
<a class="button skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{r}"><img src="{r}brand/logo.svg" width="147" height="32" alt="Dat Nguyen"></a>
    <nav aria-label="Site"><ul class="links">{li}</ul></nav>
    {follow}
  </div>
</header>
<main id="main">
  <div class="wrap">'''

def foot(r):
    cols = ''.join(f'<div><h2><a href="{r}{s}/">{c["name"]}</a></h2><ul>' + ''.join(f'<li><a href="{u}">{n}<span class="sr">: {c["name"]}</span></a></li>' for n, u in c['links']) + '</ul></div>' for s, c in CHANNELS.items())
    few = ''.join(f'<li><a href="{r}guides/{s}/">{n}</a></li>' for s, n in (('save-tokens', 'Save tokens'), ('design-md', 'DESIGN.md'), ('project-notes', 'Project notes')))
    return f'''<footer class="foot">
  <div class="wrap">{cols}<div><h2><a href="{r}guides/">Guides</a></h2><ul>{few}</ul></div></div>
</footer>'''
def end(r): return f'''
  </div>
</main>
{foot(r)}
<script src="{r}js/page.js?v={V}" defer></script>
<script>if (document.documentElement.classList.contains('can-3d')) import('{r}js/scene.min.js?v={V}').catch(() => document.documentElement.classList.remove('can-3d'));</script>
</body>
</html>
'''
def crumbs(r, *t):
    items = [f'<li><a href="{r}">Home</a></li>'] + [f'<li><a href="{u}">{n}</a></li>' if u else f'<li aria-current="page">{n}</li>' for n, u in t]
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{"".join(items)}</ol></nav>'

def card(r, d, level='h2', words=True):
    return f'''<article class="film">
          <a href="{r}{d['channel']}/{d['slug']}/">{img(r, d['poster'], '')}<{level}>{d['title']}</{level}></a>
          {'<p>' + d['card'] + '</p>' if words else ''}
        </article>'''

def channel_page(slug):
    c, r = CHANNELS[slug], '../'
    more = ''.join(f'<li><a href="{yt(v)}">{t}</a><p>{d}</p></li>' for v, t, d in c['more'])
    links = ''.join(f'<a class="button{" button-primary" if n == 0 else ""}" href="{u}">{"Follow on " if n == 0 else ""}{k}</a>' for n, (k, u) in enumerate(c['links']))
    lessons = short_lessons() if slug == 'ai-knowledge' else KEPT
    also = f'''
    <section class="also" aria-labelledby="also">
      <h2 id="also">Also on YouTube</h2>
      <ul>{more}</ul>
    </section>''' if more else ''
    return head(r, f'{slug}/', c['title'], c['lede'] + ' ' + c['about'], 'desk.jpg') + top(r, slug, True) + f'''
    {crumbs(r, ('Projects', '../projects/'), (c['name'], None))}
    <section class="intro">
      <div>
        <h1>{c['name']}</h1>
        <p class="lede">{c['lede']}</p>
        <p>{c['about']}</p>
        <div class="actions">{links}</div>
      </div>
      <div class="prop" data-prop="{c['prop']}" aria-hidden="true"></div>
    </section>
    <section class="films three" aria-label="Videos with the full story">
        {''.join(card(r, PAGES[s]) for s in c['pages'])}
    </section>{lessons}{also}''' + end(r)

def video_page(d):
    c, r = CHANNELS[d['channel']], '../../'
    facts = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in d['facts'])
    others = [PAGES[s] for s in c['pages'] if s != d['slug']]
    film = f'<a class="button" href="{yt(d["video"], d["film"][1])}">{d["film"][0]}</a>' if d['film'] else ''
    tall = ' tall' if d.get('tall') else ''
    length = f'<span>{d["length"]}</span>' if d['length'] else ''
    cover = section('cover', 'The cover picture', p('FLUX.2 klein drew it on my Mac from these words.'), prompt('Its prompt', COVERS[d['slug']])) if d['slug'] in COVERS else ''
    return head(r, f'{d["channel"]}/{d["slug"]}/', f'{d["title"]} | {c["name"]}', d['desc'], 'desk.jpg') + top(r, d['channel']) + f'''
    {crumbs(r, ('Projects', '../../projects/'), (c['name'], '../'), (d['short'], None))}
    <article>
      <header class="opening{tall}">
        <div class="opening-copy">
          <h1>{d['title']}</h1>
          <p class="lede">{d['lede']}</p>
          <dl class="facts">{facts}</dl>
        </div>
        <div class="player" data-video="{d['video']}" data-title="{html.escape(d['title'])}">
          <a href="{yt(d['video'])}">{img(r, d['poster'], '', False)}<span class="play"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg>Play video {length}</span></a>
        </div>
        {f'<div class="actions">{film}</div>' if film else ''}
      </header>
      <div class="prop wide" data-prop="{d['prop']}" aria-hidden="true"></div>{d['body'](r)}{cover}
    </article>
    <section class="films next" aria-labelledby="next">
      <h2 id="next">Next</h2>
        {''.join(card(r, o, 'h3', False) for o in others)}
    </section>''' + end(r)

def short_lessons():
    """Lessons small enough to read on the channel page itself."""
    watch = lambda v: f'<p><a href="{yt(v)}">Watch it in Vietnamese</a></p>'
    return section('pdf', 'A PDF eats your Claude limit',
        p('Claude reads the text and the picture of every page in a PDF. A Word file gives it only the text.'),
        steps(('Open the PDF as a Google Doc', 'Put it on Google Drive, right-click it and choose Open with, then Google Docs. Up to 2 MB works best.'),
              ('Save it as Word', 'File, Download, Microsoft Word (.docx).'),
              ('Send it in a new chat', 'Add the message below. If a chart matters, keep the PDF, because the Word version loses pictures.')),
        prompt('The message', 'Give me the 5 main points of this document, each with the original sentence so I can check it.'), watch('LQACCrxv_hE')) \
    + section('voice', 'A relative’s voice asks for money',
        p('A voice can be copied with AI, so knowing the voice proves nothing. Do these in order.'),
        steps(('Don’t send anything yet', 'The hurry is part of the trick.'), ('Hang up', 'Whoever it is can wait a minute.'),
              ('Call the number you saved', 'Never call back the number that just rang.'),
              ('Ask for the family password', 'Agree on one at dinner, out loud. Don’t type it into a group chat.')),
        p('Never read out a code your bank sends you. If the money is gone already, call the bank and the police at once.'), watch('BnpXHJodRho')) \
    + section('wrong', 'ChatGPT sounds sure when it’s wrong',
        p('It picks words that fit well together, and that isn’t the same as knowing. Check four things yourself: dates, numbers, names of studies and quotes.'),
        prompt('Ask this next', 'Where did you get this information? Give me the link.'),
        p('Then open the link. Sources get made up too.'), watch('p1Rj81HUE_Y'))

COVERS = {
    "43-second-anime": "An artist's wooden drawing desk by a tall window, seen from the front. A pencil stands upright by itself on a large sheet of paper and is halfway through a line drawing of a rooster. The coral red chair is empty and pushed back. A cup of tea steams beside the paper. Nobody is there. Hand-drawn anime film look: confident dark ink lines, crisp two-tone cel shading, soft morning light, pale cool grey-white walls, charcoal darks and coral red as the only strong colour. The main subject sits in the centre with room around it. No people, no letters, no logo, no watermark.",
    "mozart-smiling": "A small dark starling with speckled feathers stands alone on an open music book on a coral red harpsichord and sings with an open beak. A white powdered wig rests on a wooden stand beside it, with nobody under it. The harpsichord stool is empty. An eighteenth century room with a tall window. Nobody is there. Hand-drawn anime film look: confident dark ink lines, crisp two-tone cel shading, soft morning light, pale cool grey-white walls, charcoal darks and coral red as the only strong colour. The main subject sits in the centre with room around it. No people, no letters, no logo, no watermark.",
    "animal-twin": "A husky dog with black rectangular glasses and white headphones round its neck sits alone on a coral red stool in a small photo studio and stares straight into an old camera on a tripod with a tired, serious face. Beside it stands a second, empty stool. Nobody is behind the camera. Hand-drawn anime film look: confident dark ink lines, crisp two-tone cel shading, soft morning light, pale cool grey-white walls, charcoal darks and coral red as the only strong colour. The main subject sits in the centre with room around it. No people, no letters, no logo, no watermark.",
    "game-without-code": "A small coral red delivery motorbike with a square box on the back drives by itself down a narrow Vietnamese alley between tall thin houses, seen from the front, with an empty saddle. A white chicken runs across the road in front of it. Potted plants and tangled power lines overhead. Nobody is riding and nobody is in the street. Hand-drawn anime film look: confident dark ink lines, crisp two-tone cel shading, soft morning light, pale cool grey-white walls, charcoal darks and coral red as the only strong colour. The main subject sits in the centre with room around it. No people, no letters, no logo, no watermark."
}

KEPT = '''<section class="kept" aria-labelledby="kept">
      <header><h2 id="kept">Half of it gets thrown away</h2><p>161 drawings for three films. 82 made it in.</p></header>
      <dl><div><dt>Anime fight</dt><dd><span class="cells" aria-hidden="true"><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></span><span><strong>30</strong> of 38</span></dd></div><div><dt>Mozart</dt><dd><span class="cells" aria-hidden="true"><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></span><span><strong>21</strong> of 54</span></dd></div><div><dt>Ghost</dt><dd><span class="cells" aria-hidden="true"><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i class=in></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></span><span><strong>31</strong> of 69</span></dd></div></dl>
      <p class="key"><i class="in"></i> In the film <i></i> Thrown away</p>
    </section>'''

def write(path, text):
    f = ROOT / path / 'index.html'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)
    print(path)

if __name__ == '__main__':
    import guides, site_pages
    for s in CHANNELS: write(s, channel_page(s))
    for d in PAGES.values(): write(f"{d['channel']}/{d['slug']}", video_page(d))
    write('about', site_pages.about())
    write('projects', site_pages.projects())
    write('guides', guides.hub())
    for g in guides.GUIDES.values(): write(f"guides/{g['slug']}", guides.page(g))
