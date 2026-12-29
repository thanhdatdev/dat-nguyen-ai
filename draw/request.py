"""Pictures for the page, drawn by FLUX.2 klein on this Mac. request.py NAME[:SEED]... prints the request."""
import json, sys
LOOK = ("Hand-drawn anime film look: confident dark ink lines, crisp two-tone cel shading, soft morning light, "
        "pale cool grey-white walls, charcoal darks and coral red as the only strong colour. "
        "The main subject sits in the centre with room around it. No people, no letters, no logo, no watermark.")
R = {
 "desk": "An artist's wooden drawing desk by a tall window, seen from the front. A pencil stands upright by itself on a large sheet of paper and is halfway through a line drawing of a rooster. The coral red chair is empty and pushed back. A cup of tea steams beside the paper. Nobody is there.",
 "husky": "A husky dog with black rectangular glasses and white headphones round its neck sits alone on a coral red stool in a small photo studio and stares straight into an old camera on a tripod with a tired, serious face. Beside it stands a second, empty stool. Nobody is behind the camera.",
 "starling": "A small dark starling with speckled feathers stands alone on an open music book on a coral red harpsichord and sings with an open beak. A white powdered wig rests on a wooden stand beside it, with nobody under it. The harpsichord stool is empty. An eighteenth century room with a tall window. Nobody is there.",
 "alley": "A small coral red delivery motorbike with a square box on the back drives by itself down a narrow Vietnamese alley between tall thin houses, seen from the front, with an empty saddle. A white chicken runs across the road in front of it. Potted plants and tangled power lines overhead. Nobody is riding and nobody is in the street.",
}
if __name__ == "__main__":
    rows = []
    for x in sys.argv[1:] or R:
        n, _, seed = x.partition(":")
        rows.append({"prompt": R[n] + " " + LOOK, "width": 1024, "height": 832, "seed": int(seed or 101), "file": f"out/{n}-{seed or 101}.png"})
    print(json.dumps({"pictures": rows}, ensure_ascii=False))
