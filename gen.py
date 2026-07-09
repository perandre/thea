#!/usr/bin/env python3
"""Generate missing game art with Gemini flash image model -> assets/."""
import base64, json, os, sys, time, urllib.request

KEY = os.environ['GEMINI_API_KEY']
MODEL = 'gemini-3.1-flash-image'
ASSETS = '/Users/pesh/Sites/thea/assets'

STYLE = ('Storybook painterly illustration for a dress-up game for young girls, '
         'soft dreamy light, magical pink-and-gold palette, matching the art style '
         'of the attached reference image. No people, no animals, no text, no watermark, no logo.')
SCENE = ('Wide 16:9 scene. The horizon sits about one third up from the bottom edge; '
         'the entire bottom third is an open, empty, walkable ground with no objects, '
         'so a character can be composited walking there.')

JOBS = [
  # (outfile, reference image, prompt, aspect)
  ('town-park.png', 'env-main.png',
   f'{STYLE} {SCENE} A magical town park: rolling green lawns, big friendly leafy trees, '
   'a small sparkling fountain in the middle distance, a soft rainbow in the sky, '
   'a little duck pond, flowers along the sides, fluffy clouds.', '16:9'),
  ('town-strand.png', 'env-main.png',
   f'{STYLE} {SCENE} A sunny magical beach: calm turquoise sea meeting the sky, a tiny white '
   'sailboat far out, one palm tree on the left, a striped parasol on the right in the middle '
   'distance, seashells sparse near the waterline, warm golden sand as the open foreground.', '16:9'),
  ('town-slott.png', 'env-main.png',
   f'{STYLE} {SCENE} A fairy-tale princess castle with pink turrets and golden flags on a gentle '
   'hill in the middle distance, dusk sky in purple and pink with early stars and sparkles, '
   'rose bushes along the sides, a smooth path crossing the open foreground toward the gate.', '16:9'),
  ('backdrop.png', 'env-main.png',
   f'{STYLE} A glamorous dressing-room studio interior, symmetric composition: a tall golden arch '
   'alcove centered with a soft glowing spotlight, elegant pink curtains at both sides, warm fairy '
   'lights, subtle sparkles, the bottom quarter is a clean empty stage floor centered where a doll '
   'will be composited standing. 16:9.', '16:9'),
  ('look-08.png', 'base.png',
   'Edit the attached character image. Keep EXACTLY the same girl: same pose, same framing, same '
   'camera, same face and face position, same hairstyle, same proportions, same flat light-gray '
   'studio background. ONLY change her clothing into: a colorful boho festival outfit — rainbow '
   'fringe skirt, denim vest with patches, colorful friendship bracelets, and cute pink glitter '
   'ankle boots that clearly match the outfit. Full body visible, feet flat on the ground, '
   'no text, no watermark.', None),
  ('look-10.png', 'base.png',
   'Edit the attached character image. Keep EXACTLY the same girl: same pose, same framing, same '
   'camera, same face and face position, same hairstyle, same proportions, same flat light-gray '
   'studio background. ONLY change her clothing into: a shimmering mermaid-dream gown — iridescent '
   'teal-aqua scale-pattern fitted dress, pearl and seashell details, subtle sea-glitter. The gown '
   'is FLOOR-LENGTH and flares out at the very bottom, fully covering and hiding her feet — NO '
   'shoes, sneakers, or feet visible at all, just the hem of the gown pooling on the ground. '
   'Full body visible, no text, no watermark.', None),
]

# optional filter: `python3 gen.py look-08 look-10` regenerates only those
if len(sys.argv) > 1:
    want = set(sys.argv[1:])
    JOBS = [j for j in JOBS if j[0] in want or j[0].removesuffix('.png') in want]

def gen(outfile, ref, prompt, aspect, tries=3):
    with open(f'{ASSETS}/{ref}', 'rb') as f:
        ref_b64 = base64.b64encode(f.read()).decode()
    body = {
        'contents': [{'parts': [
            {'inline_data': {'mime_type': 'image/png', 'data': ref_b64}},
            {'text': prompt},
        ]}],
        'generationConfig': {'responseModalities': ['IMAGE']},
    }
    if aspect:
        body['generationConfig']['imageConfig'] = {'aspectRatio': aspect}
    req = urllib.request.Request(
        f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent',
        data=json.dumps(body).encode(),
        headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                resp = json.load(r)
            parts = resp['candidates'][0]['content']['parts']
            img = next(p['inlineData']['data'] for p in parts if 'inlineData' in p)
            with open(f'{ASSETS}/{outfile}', 'wb') as f:
                f.write(base64.b64decode(img))
            print(f'OK {outfile}', flush=True)
            return
        except Exception as e:
            detail = ''
            if hasattr(e, 'read'):
                try: detail = e.read().decode()[:300]
                except Exception: pass
            print(f'retry {outfile} ({attempt+1}): {e} {detail}', flush=True)
            time.sleep(5)
    print(f'FAILED {outfile}', flush=True)

for job in JOBS:
    gen(*job)
print('all done', flush=True)
