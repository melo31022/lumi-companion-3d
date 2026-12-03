# Source-only releases

Lumi's release workflow supports both automatic tag publishing and manual dispatch. It creates a GitHub Release with generated release notes and does not upload executable files, installers or other binary assets.

## Publish from the GitHub website

1. Open the repository's **Actions** tab.
2. Select **Source Release** in the workflow list.
3. Select **Run workflow** on the main branch.
4. Keep the tag as v1.0.0 for the first release, then run the workflow.
5. Open the repository's **Releases** page to see the published release.

The workflow creates the tag from the current main branch when needed. If a release with that tag already exists, it does nothing.

## Publish with Git

~~~bash
git switch main
git pull
git tag v1.0.0
git push origin v1.0.0
~~~

Use the next semantic version tag for later releases, such as v1.0.1.

## What appears in a release

No EXE, installer, bundled model, database, API key or generated audio is uploaded. GitHub automatically exposes its **Source code (zip)** archive for the selected tag. GitHub also automatically exposes its standard **Source code (tar.gz)** archive; GitHub does not provide a repository setting to hide only that automatic source archive.
