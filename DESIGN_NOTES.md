# Profile design notes

## Positioning

The profile is designed as an evidence-first landing page for an AI systems engineer—not a résumé, skill cloud, or generic “hacker” page. Its information order is intentional:

1. **Identity:** production voice agents, evaluation infrastructure, open developer tools.
2. **Proof:** four public systems that match the initial pin strategy.
3. **Technical judgment:** a focused failure reproduction rather than a broad list of technologies.
4. **Operating thesis:** observe, constrain, prove, publish.
5. **Exit:** one primary route to the personal website.

## Visual system

The signal console turns the familiar matrix/terminal language into a real systems diagram. Its three rows are Amir's public focus areas; its columns—ingest, reason, verify, act—describe the lifecycle of an operational AI system. The motion is a scanning signal, not decorative code rain.

- The animation is a committed GIF. It does not call a tracking or rendering service.
- A matching static SVG is served to visitors who prefer reduced motion.
- The dark console is intentionally self-contained and high-contrast on GitHub's light and dark themes.
- The SVG includes a title and description; the README image includes descriptive alt text.

## Research applied

- GitHub profile READMEs require a public repository whose name matches the account username, with a non-empty root `README.md`.
- GitHub recommends relative paths for repository-hosted images.
- GitHub documents the `<picture>` element and media queries for responsive or theme-aware imagery.
- GitHub supports GIF and SVG assets, but its documentation says SVG animation is not supported reliably; therefore motion is delivered as GIF with an SVG fallback.
- High-signal profiles such as Anthony Fu's and Sebastián Ramírez's prioritize a concise identity, recognizable proof, and clear exits. The profile borrows that discipline, not their visual style.
- No third-party stats cards, streak counters, visitor counters, typing services, or badge walls are used. These add maintenance risk and weak signal relative to direct project proof.

## Maintenance

Regenerate the GIF after editing the renderer:

```bash
python3 scripts/render_signal_console.py
```

Validate the package:

```bash
python3 -m pip install --requirement requirements-dev.txt
python3 scripts/validate_profile.py
xmllint --noout assets/signal-console.svg
```

The same profile and asset validation runs in GitHub Actions on every pull request and push to `main`.

The four selected-system entries should stay synchronized with the public pins. Do not add a repository until its visibility and publication readiness have been explicitly approved.
