<div align="center">

<picture>
  <source media="(prefers-color-scheme: light)" srcset=".github/readme/banner-light.webp">
  <img src=".github/readme/banner-dark.webp" alt="Boréale: Nintendo Switch homebrew and libraries" width="760">
</picture>

</div>

# Boréale

Homebrew for the Nintendo Switch, and the libraries, protocol and data behind it. Free and open source.

This repository holds the website [boreale.dev](https://boreale.dev/?utm_source=github&utm_medium=readme) and the brand files. Each project has its own repository.

[![Site](https://github.com/boreale-labs/boreale/actions/workflows/site.yml/badge.svg)](https://github.com/boreale-labs/boreale/actions/workflows/site.yml)
[![Brand](https://github.com/boreale-labs/boreale/actions/workflows/brand.yml/badge.svg)](https://github.com/boreale-labs/boreale/actions/workflows/brand.yml)

## Projects

| Applications | | Status |
|---|---|---|
| [**PlayGuard**](https://github.com/boreale-labs/PlayGuard) | Nintendo Switch parental controls, set on the console. C++. [Site](https://guard.boreale.dev/?utm_source=github&utm_medium=readme) | ![released](https://img.shields.io/badge/status-released-2EE6C0) |
| [**Pulka**](https://github.com/boreale-labs/Pulka) | Client for a self-hosted game library, on the Switch. C++. [Site](https://pulka.boreale.dev/?utm_source=github&utm_medium=readme) | ![coming soon](https://img.shields.io/badge/status-coming%20soon-A9B6CC) |
| [**Boréale for Home Assistant**](https://github.com/boreale-labs/boreale-ha) | Home Assistant integration: the console's state and limits over MQTT. Python. [Site](https://ha.boreale.dev/?utm_source=github&utm_medium=readme) | ![early preview](https://img.shields.io/badge/status-early%20preview-33BBFF) |
| [**Lantern Bridge**](https://github.com/boreale-labs/lantern-bridge) | Serves folders, Ownfoil, AeroFoil, RomM or a Tinfoil shop over Lantern. Python, Docker. [Site](https://bridge.lantern.boreale.dev/?utm_source=github&utm_medium=readme) | ![coming soon](https://img.shields.io/badge/status-coming%20soon-A9B6CC) |

| Libraries, protocol and data | | Status |
|---|---|---|
| [**Aurore**](https://github.com/boreale-labs/Aurore) | C++23 UI library for consoles, phones, desktops and the browser, from borealis. [Site](https://aurore.boreale.dev/?utm_source=github&utm_medium=readme) | ![released](https://img.shields.io/badge/status-released-2EE6C0) |
| [**boreale-kit**](https://github.com/boreale-labs/boreale-kit) | Screens and flows shared by PlayGuard and Pulka. C++23. | ![released](https://img.shields.io/badge/status-released-2EE6C0) |
| [**boreale-link**](https://github.com/boreale-labs/boreale-link) | MQTT 5.0 / 3.1.1 and TLS for Switch homebrew, without allocation. C. | ![released](https://img.shields.io/badge/status-released-2EE6C0) |
| [**Lantern**](https://github.com/boreale-labs/lantern) | Open protocol between game library servers and their clients. REST, JSON. [Site](https://lantern.boreale.dev/?utm_source=github&utm_medium=readme) | ![draft](https://img.shields.io/badge/status-draft-8A5CFF) |
| [**lantern-sdk**](https://github.com/boreale-labs/lantern-sdk) | Client and server libraries for Lantern, in eight languages. [Site](https://sdk.lantern.boreale.dev/?utm_source=github&utm_medium=readme) | ![released](https://img.shields.io/badge/status-released-2EE6C0) |
| [**Atlas**](https://github.com/boreale-labs/Atlas) | Open data on games per platform, as JSON files, with an explorer. [Site](https://atlas.boreale.dev/?utm_source=github&utm_medium=readme) | ![early preview](https://img.shields.io/badge/status-early%20preview-33BBFF) |
| [**Bivouac**](https://github.com/boreale-labs/Bivouac) | Index of homebrew for Nintendo, PlayStation and Xbox consoles, and for TVs, read again every day at its source. Hosts no program. [Site](https://bivouac.boreale.dev/?utm_source=github&utm_medium=readme) | ![early preview](https://img.shields.io/badge/status-early%20preview-33BBFF) |

> [!NOTE]
> The Switch apps need a console with custom firmware (Atmosphère), at your own risk. [PlayGuard](https://guard.boreale.dev/simulator/?utm_source=github&utm_medium=readme) and [Pulka](https://pulka.boreale.dev/simulator/?utm_source=github&utm_medium=readme) have a simulator that runs in a browser. None of the projects supports a service that distributes games without the rights to do so.

## In this repository

- **[`site/`](site/README.md)**: the website at [boreale.dev](https://boreale.dev/?utm_source=github&utm_medium=readme), in the consoles' fifteen languages. Each project's own site is one of its sub-domains.
- **[`branding/`](branding/README.md)**: every project's mark, icon and wordmarks from one set of templates, the colours, the type and the tone, as SVG and PNG.

What the sites share is in [boreale-site](https://github.com/boreale-labs/boreale-site).

## Build the site

```sh
git submodule update --init           # library/boreale-site, what Boréale's sites share
python3 tools/build_site.py build     # the pages, in build/
python3 tools/check_site.py build     # links, catalogs, Content-Security-Policy
python3 library/boreale-site/tools/site_layout.py build    # phones to desktop, and axe (Playwright for Python)
python3 -m http.server -d build 8000  # then http://localhost:8000/
```

Python 3 and nothing else. `node tools/export-branding.mjs` renders the PNGs again from the SVGs (Playwright).

## Contributing

A change is a pull request against `main`, checked by CI. [`CONTRIBUTING.md`](CONTRIBUTING.md) lists the checks, how a text reaches the fifteen languages and how a mark is redrawn. Questions and bug reports go in the [issues](https://github.com/boreale-labs/boreale/issues).

## How it's made

[![Human-led, AI-assisted](https://raw.githubusercontent.com/boreale-labs/boreale/main/branding/badge-ai.svg)](https://boreale.dev/how/?utm_source=github&utm_medium=readme)

Boréale is built by [JigSawFr](https://github.com/JigSawFr), a full-stack
engineer who has shipped production software for years, with AI coding
assistants as part of the toolbox.

- **I decide**: architecture, scope, what ships and what doesn't.
- **AI helps write**: first drafts of code and tests, docs, and the translations.
- **I review everything**: every change is read, tested and signed before it reaches
  `main`.

Nothing on the site calls an AI service. More on [boreale.dev](https://boreale.dev/how/?utm_source=github&utm_medium=readme).

## License and credits

The code and the pages: **GPLv3**, as PlayGuard, Pulka and Aurore (see [`LICENSE`](LICENSE)). The fonts (`library/boreale-site/assets/fonts/`, served with the site) are under the **SIL Open Font License** (their `OFL-*.txt`), except the language menu's flags (`twemoji-flags.woff2`, cut out of Twemoji's): **CC-BY 4.0** (`LICENSE-twemoji-flags.txt`). The marks and the names Boréale, PlayGuard, Pulka and Aurore identify these projects: use them to point to the projects, not for your own.

<sub>Not affiliated with or endorsed by Nintendo. Nintendo Switch is a trademark of Nintendo.</sub>
