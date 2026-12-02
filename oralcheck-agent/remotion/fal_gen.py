"""Generate or edit reel images on fal with a hard spend cap.

    python3 fal_gen.py gen  <name> <model> "<prompt>"
    python3 fal_gen.py edit <name> "<prompt>" <source-name> [<source-name> ...]

Models: qwen (fal-ai/qwen-image, $0.02/MP), nano (fal-ai/nano-banana, $0.0398/image).
Edits use fal-ai/nano-banana/edit ($0.0398/image) so the picture stays consistent.
Every call is logged to fal_spend.log with its estimated cost; a call that would pass CAP is refused.
Saved to public/<name>.png, and the fal URL is kept in fal_urls.json so edits can chain without re-uploading.
"""
import json, os, re, sys, urllib.request, datetime, pathlib

HERE = pathlib.Path(__file__).parent
CAP = float(os.environ.get("FAL_CAP", "2.00"))
LOG = HERE / "fal_spend.log"
URLS = HERE / "fal_urls.json"
KEY = next(l.split("=", 1)[1].strip().strip('"') for l in open(HERE.parent / ".env") if l.startswith("FAL_KEY="))
NEG = "text, letters, labels, watermark, logo, brand, people, face, hands, fingers"


def spent() -> float:
    if not LOG.exists():
        return 0.0
    return sum(float(m) for m in re.findall(r"est \$([0-9.]+)", LOG.read_text()))


def call(endpoint: str, body: dict) -> dict:
    req = urllib.request.Request(f"https://fal.run/{endpoint}", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Key {KEY}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


def save(name: str, model: str, cost: float, res: dict):
    url = res["images"][0]["url"]
    urllib.request.urlretrieve(url, HERE / "public" / f"{name}.png")
    urls = json.loads(URLS.read_text()) if URLS.exists() else {}
    urls[name] = url
    URLS.write_text(json.dumps(urls, indent=1))
    with open(LOG, "a") as f:
        f.write(f"{datetime.datetime.utcnow():%Y-%m-%dT%H:%M:%SZ} {model} {name} est ${cost:.3f}\n")
    print(f"saved public/{name}.png  (${cost:.3f}; total ${spent():.3f} of ${CAP:.2f})")


def datauri(name: str) -> str:
    import base64
    data = (HERE / "public" / f"{name}.png").read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode()


def guard(cost: float):
    if spent() + cost > CAP:
        sys.exit(f"refused: would bring spend to ${spent() + cost:.3f}, cap ${CAP:.2f}")


def main():
    mode, name = sys.argv[1], sys.argv[2]
    if mode == "gen":
        model, prompt = sys.argv[3], sys.argv[4]
        if model == "qwen":
            cost = 0.02 * 864 * 1536 / 1e6
            guard(cost)
            res = call("fal-ai/qwen-image", {"prompt": prompt, "negative_prompt": NEG, "image_size": {"width": 864, "height": 1536},
                                             "num_images": 1, "output_format": "png", "num_inference_steps": 30, "guidance_scale": 2.5})
        else:
            cost = 0.0398
            guard(cost)
            res = call("fal-ai/nano-banana", {"prompt": prompt, "num_images": 1, "aspect_ratio": "9:16", "output_format": "png"})
        save(name, model, cost, res)
    elif mode == "edit":
        prompt, sources = sys.argv[3], sys.argv[4:]
        urls = json.loads(URLS.read_text())
        cost = 0.0398
        guard(cost)
        res = call("fal-ai/nano-banana/edit", {"prompt": prompt, "image_urls": [urls[s] if s in urls else datauri(s) for s in sources], "num_images": 1,
                                               "aspect_ratio": "9:16", "output_format": "png"})
        save(name, "nano-edit", cost, res)


if __name__ == "__main__":
    main()
