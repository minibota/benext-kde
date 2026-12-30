# Contributing to BeNext KDE

Use English for issues, pull requests, commit messages, documentation and user-facing text.

## Report a problem

Search [existing issues](https://github.com/minibota/benext-kde/issues) first. Include the BeNext version or commit, distribution, Plasma version, session type, and steps to reproduce. Describe what you expected and what happened.

For panel or rendering issues, include the variant, display scale and panel height. For a [missing icon](docs/ICONS.md#missing-icons), include the application’s package source and the relevant `Icon=` value from its desktop entry.

Use sample data in screenshots. Remove private workspace names, file paths, notifications, account details and credentials from images and logs before posting.

## Prepare a pull request

1. Create a branch from `main` and keep the change focused. Explain the problem and how a reviewer can verify the fix.
2. For generated assets, edit the source or generator, [regenerate the affected files](docs/TESTS.md#regenerate-assets) and commit both together. Check the diff for unrelated output.
3. For visual changes, show **Light and Dark** at the same scale. Check small icons at their actual display size. The [preview tools](tools/preview/README.md) can render both variants offscreen.
4. For installer changes, preserve existing user settings and the legacy Beryllium package IDs. Test upgrades, a second run and restoration in a disposable profile.

The protected `main` branch requires a pull request, a passing **BeNext installer** check, resolved conversations and linear history. Use squash or rebase when merging.

Run both Python suites from the repository root. Install Node.js for the Plasma panel scripting tests and GTK 3 with PyGObject for the window button tests.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B tools/release/test_launch.py -v
```

Run the relevant [native, QML or live desktop checks](docs/TESTS.md). List what passed, what you skipped and which checks used a simulated session.

## Licensing and attribution

By submitting a contribution, you agree to license your work under the [terms for each file](LICENSE.md). Software, scripts, themes and configuration use `GPL-3.0-or-later`. Documentation and original artwork, including icons, cursors and wallpapers, use `CC-BY-SA-4.0`.

When adding files, check [REUSE.toml](REUSE.toml) and update the path rules if needed. Run `reuse lint` with the [REUSE tool](https://reuse.software/) from the repository root to verify coverage. Check that the rules assign each file the intended license, especially when a package combines images and configuration.

Only submit material you have the right to contribute. For third-party work, identify the creator, source URL, license and modifications in [ATTRIBUTIONS.md](ATTRIBUTIONS.md). Preserve required notices and check that the terms allow the intended redistribution. If the rights are unclear, open an issue with a link to the source before submitting the asset.

For brand icons, check the brand owner’s usage guidelines. The project licenses grant no trademark rights. Avoid designs or wording that suggest official endorsement.
