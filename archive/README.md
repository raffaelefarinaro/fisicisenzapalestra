# Fisici Senza Palestra

Build from the repository root in a clean checkout with Python 3.12:

```sh
python -m pip install -r archive/requirements.txt
python archive/build.py
python -m http.server --bind 127.0.0.1 --directory dist
```

Open `http://127.0.0.1:8000/`. The globe uses a same-origin texture, so serve the site over HTTP. Drag in either direction, tap to spin, or use the arrow keys and Home. With JavaScript disabled the static illustration remains visible.

`articles/` contains the 173 standalone HTML fragments. Each filename is also its public URL. `archive/catalog.json` stores bylines, titles, topics and covers. `archive/redirects.json` maps old routes to current pages. Images are in `media/`. No CMS, external scripts, or hosted fonts are required.

Every build checks the inventory, article bodies, internal links, anchors and image files. These checks run offline and cannot establish the availability of third-party pages. GitHub Actions publishes a fresh `dist/` on pushes to master or manual dispatch. The workflow does not change DNS.

The reader keeps article filenames and bylines. The About page is an editorial summary. Legacy listings redirect to the archive. Unavailable illustrations are marked in the text.

The featured images come from the original articles. The stippled Moon uses [three.js moon_1024.jpg](https://github.com/mrdoob/three.js/blob/dev/examples/textures/planets/moon_1024.jpg) as a texture. Local DM Sans and Newsreader files are from Fontsource. Repository and font licenses are included in static/.

## Migration notes

The original export can be inspected at commit `5059479`. The archive retains the text of all 173 articles. Of 558 inline image placements, seven redundant duplicates were omitted, 483 are shown and 68 are marked as unavailable. Preserve those notices until a replacement has been verified. References to unavailable sites retain their citation text; the original URL is in the title attribute where available.

Recovered illustrations in `media/restored/`:

- Olbers and relativity: originals with URL-encoded filenames from the export. Nitroglycerin: repository revision `10cab26e73`.
- [Kepler formula](https://wikimedia.org/api/rest_v1/media/math/render/svg/84d1c89a752be7322b70e4ddf8a9919fdd0d6f8e), [second formula](https://wikimedia.org/api/rest_v1/media/math/render/svg/8c6ee5510ba3c7d6664775c0e76b53e72468303a), [Beethoven](https://commons.wikimedia.org/wiki/File:Beethoven.jpg), [Newton’s cannon](https://commons.wikimedia.org/wiki/File:Newton_Cannon.svg) and [triboluminescence](https://media0.giphy.com/media/CwUEJAoTpxi0g/giphy.gif).
- Wikimedia Commons source matches by filename and proportions: [Kamerlingh Onnes](https://commons.wikimedia.org/wiki/File:Kamerlingh_portret.jpg), [Walther Meissner](https://commons.wikimedia.org/wiki/File:Walther_Meissner.jpg), [black body](https://commons.wikimedia.org/wiki/File:Black_body.svg) and [Maxwell’s demon](https://commons.wikimedia.org/wiki/File:Maxwell%27s_demon.svg). These are not verified byte-for-byte copies of the original derivatives.
