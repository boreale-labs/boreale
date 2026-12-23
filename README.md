<div align="center">

<picture>
  <source media="(prefers-color-scheme: light)" srcset=".github/readme/banner-light.webp">
  <img src=".github/readme/banner-dark.webp" alt="Boréale: homebrew for the long nights" width="100%">
</picture>

### Boréale — Homebrew for the long nights.

Free apps for the Switch at home: limits the console keeps, your own game library,<br>
and what it takes to build more.

[**boreale.dev**](https://boreale.dev/?utm_source=github&utm_medium=readme) ·
[**Try&nbsp;PlayGuard**](https://guard.boreale.dev/simulator/?utm_source=github&utm_medium=readme) ·
[**Releases**](https://boreale.dev/news/?utm_source=github&utm_medium=readme)

</div>

## What brings you here?

**My children.** [PlayGuard](https://github.com/boreale-labs/PlayGuard) puts a limit for each day, a bedtime and a PIN on the console itself. No phone, no Nintendo account, no internet. ![released](https://img.shields.io/badge/status-released-2EE6C0)

<a href="https://github.com/boreale-labs/PlayGuard">
<picture>
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/boreale-labs/PlayGuard/main/.github/readme/today-light.webp">
  <img src="https://raw.githubusercontent.com/boreale-labs/PlayGuard/main/.github/readme/today-dark.webp" alt="PlayGuard: 40 minutes left out of 2 hours, extra time in one press, and the bedtime at 21:00" width="100%">
</picture>
</a>

**My game library.** [Pulka](https://github.com/boreale-labs/Pulka) shows the games of your own server on the console, ready to install. ![coming soon](https://img.shields.io/badge/status-coming%20soon-A9B6CC)<br>
[Lantern Bridge](https://github.com/boreale-labs/lantern-bridge) puts the games you already have, in folders or on a server, in front of your consoles. ![coming soon](https://img.shields.io/badge/status-coming%20soon-A9B6CC)

**My home.** [Boréale for Home Assistant](https://github.com/boreale-labs/boreale-ha) brings the Switch's play time and limits into the house, over your own network. ![early preview](https://img.shields.io/badge/status-early%20preview-33BBFF)

**My own software.** Everything the apps are built with is here to use:

| Project | What it gives you | Status |
|---|---|---|
| [**Aurore**](https://github.com/boreale-labs/Aurore) | A console's own look and feel for your C++ app, on every screen. [Site](https://aurore.boreale.dev/?utm_source=github&utm_medium=readme) | ![released](https://img.shields.io/badge/status-released-2EE6C0) |
| [**Lantern**](https://github.com/boreale-labs/lantern) | One open protocol between a game server and every app. [Site](https://lantern.boreale.dev/?utm_source=github&utm_medium=readme) | ![draft](https://img.shields.io/badge/status-draft-8A5CFF) |
| [**lantern-sdk**](https://github.com/boreale-labs/lantern-sdk) | Lantern in your own code, client and server, in eight languages. | ![released](https://img.shields.io/badge/status-released-2EE6C0) |
| [**Atlas**](https://github.com/boreale-labs/Atlas) | A map of games, from platform to platform, as open data. [Site](https://atlas.boreale.dev/?utm_source=github&utm_medium=readme) | ![early preview](https://img.shields.io/badge/status-early%20preview-33BBFF) |
| [**boreale-link**](https://github.com/boreale-labs/boreale-link) | Your homebrew on your home network: MQTT and TLS. | ![released](https://img.shields.io/badge/status-released-2EE6C0) |
| [**boreale-kit**](https://github.com/boreale-labs/boreale-kit) | What the Boréale apps share, written once in C++23. | ![released](https://img.shields.io/badge/status-released-2EE6C0) |

> [!NOTE]
> The apps need a Switch with **custom firmware (Atmosphère)**, at your own risk. To try PlayGuard or Pulka, any browser is enough. They work with games you own: none of them supports a service that distributes games without the rights to do so.

## What this repository holds

- **[`site/`](site/README.md)**: the website at [boreale.dev](https://boreale.dev/?utm_source=github&utm_medium=readme), in the consoles' fifteen languages. Each project's own site is one of its sub-domains.
- **[`branding/`](branding/README.md)**: every project's mark, icon and wordmarks from one set of templates, the colours, the type and the tone, as SVG and PNG.

What the sites share, the landscape first, is in [boreale-site](https://github.com/boreale-labs/boreale-site).

## Contributing

[![Site](https://github.com/boreale-labs/boreale/actions/workflows/site.yml/badge.svg)](https://github.com/boreale-labs/boreale/actions/workflows/site.yml)
[![Brand](https://github.com/boreale-labs/boreale/actions/workflows/brand.yml/badge.svg)](https://github.com/boreale-labs/boreale/actions/workflows/brand.yml)

A change is a pull request against `main`, checked by CI. [`CONTRIBUTING.md`](CONTRIBUTING.md) lists the checks, how a text reaches the fifteen languages and how a mark is redrawn. Questions and bug reports go in the [issues](https://github.com/boreale-labs/boreale/issues).

## Build the site

```sh
git submodule update --init           # library/boreale-site, what Boréale's sites share
python3 tools/build_site.py build     # the pages, in build/
python3 tools/check_site.py build     # links, catalogs, Content-Security-Policy
python3 library/boreale-site/tools/site_layout.py build    # phones to desktop, and axe (Playwright for Python)
python3 -m http.server -d build 8000  # then http://localhost:8000/
```

Python 3 and nothing else. `node tools/export-branding.mjs` renders the PNGs again from the SVGs (Playwright).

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
