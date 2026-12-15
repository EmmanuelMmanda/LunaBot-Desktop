# Contributing to LunaBot public documentation

The permanent branches are `main` (published site and releases) and `develop` (documentation integration). Use short-lived branches from `develop` for proposed changes:

- `feature/<issue>-<short-description>` for new guides or capabilities.
- `fix/<issue>-<short-description>` for corrections.
- `release/<version>` for candidate review and release-specific edits.
- `hotfix/<version>-<short-description>` for urgent published-site corrections.

Open a pull request into `develop`, check links, accessibility, responsive layouts, image privacy, and release claims, then merge after review. Promote reviewed release content from `develop` into `main` and tag the corresponding public release. Merge release corrections back into `develop`. Delete short-lived branches only after their work is merged and linked worktrees are clean.

Do not publish private LunaBot source, account data, credentials, signing keys, or private diagnostics here. Never force-push `main` or `develop`, and never move an existing release tag.

The public repo's `develop` branch was initialized from the published `main` tip on 2026-10-05. Legacy draft edits were preserved in a local-only stash and were not promoted because their release wording predates the current pilot pages. The current `main` content remains authoritative.

## Website maintenance

The site leads Windows users from verification to a first Paper session. Keep the local Figtree type and crescent, blue primary actions, neutral reading surfaces, generous section spacing and short transitions that respect reduced motion. Guide links should name a task and use the app’s labels. Show only approved Demo or disposable Paper captures, with a caption identifying the environment.

Edit the HTML between the Content markers in `docs/`. The Python standard library script in `scripts/build.py` owns shared navigation, page metadata, guide order and search. Start each guide section with `<section id="stable-anchor"><h2>Task name</h2>`. Preserve existing anchors. Run with Python 3.10 or newer.

```sh
python scripts/build.py
python scripts/check.py
python -m http.server 8964 --bind 127.0.0.1 --directory docs
```

Review at http://127.0.0.1:8964/ and commit the refreshed HTML and search index together. Pages serves the checked-in files directly. Static links and articles work without JavaScript. Search loads a same-origin index on demand and keeps queries in memory. Each page links directly to the same verified Windows EXE. Before changing STABLE_VERSION in scripts/build.py, download the public release installer and verify its SHA-256 against the release manifest and docs/SHA256SUMS.txt. Refresh version, size, signing details, PowerShell examples and release notes together. Keep prereleases out of the download path. To roll back a website change, revert its reviewed commit through the normal branch flow and recheck links. Never move release tags.

### Documentation checks

Run `python scripts/build.py --check` to compare generated files without changing them. A normal build refreshes the site navigation, search index, README guide table and `docs/WORKSTATION-GUIDE.md` together. Edit the shared guide names, summaries and groups in `scripts/build.py`. Keep new features in the PREVIEW list until the corresponding public installer has been verified.

The Check public documentation workflow runs on pull requests, pushes to develop and manual checks. The Pages workflow calls the same checks before deployment from main. The worker reads only this public repository. It cannot inspect a private application build or determine that a feature shipped. Add reviewed public content and synthetic screenshots here when the app changes. A failed check blocks the deployment and lists the files to refresh.
