# Fisici Senza Palestra

Build from the repository root in a clean checkout with Python 3.12:

```sh
python -m pip install beautifulsoup4==4.15.0
python archive/build.py
```

Open `dist/index.html`. The original HTML and media are read-only inputs. No CMS is needed. GitHub Actions publishes a fresh `dist/` on pushes to master or manual dispatch. The workflow does not change DNS.

The reader keeps article filenames and bylines. The About page is an editorial summary. Legacy listings redirect to the archive. Unavailable illustrations are marked in the text.

The featured images come from the original articles. The stippled Moon uses [three.js moon_1024.jpg](https://github.com/mrdoob/three.js/blob/dev/examples/textures/planets/moon_1024.jpg) as a texture. Local DM Sans and Newsreader files are from Fontsource. Repository and font licenses are included in static/.
