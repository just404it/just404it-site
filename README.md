# Just404it

[**View the portfolio**](https://just404it.github.io/just404it-site/) · [Browse 100 Games in 5 Years](https://just404it.github.io/just404it-site/archive/) · [Research](https://www.just404it.com/research/)

Games, interactive stories and research by James Earl Cox III. The archive supports title and number searches, filters, and URLs you can share. Try [game 61](https://just404it.github.io/just404it-site/archive/?q=61) or [tabletop projects](https://just404it.github.io/just404it-site/archive/?type=tabletop).

## Run locally

The HTML is ready to serve. From the repository root, run `python -m http.server 8000 --bind 127.0.0.1` and open [localhost](http://127.0.0.1:8000/).

## Update the site

The [project catalog](data/portfolio.json) feeds the [page templates](templates/). Python 3.10 or newer and Jinja render static pages. Search, gallery controls and color preferences use vanilla JavaScript. The links and project pages work without scripts.

```sh
python -m pip install -r requirements.txt
python tools/build.py
python tools/check.py
```

The site uses [Inter](assets/type/inter.LICENSE.txt) and [IBM Plex Mono](assets/type/plex.LICENSE.txt). Game artwork and branding belong to their respective creators.
