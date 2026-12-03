# Source-only releases

The release workflow is triggered when a version tag matching v* is pushed.

~~~bash
git switch main
git pull
git tag v1.0.0
git push origin v1.0.0
~~~

The GitHub Actions workflow creates a GitHub Release with generated release notes and uploads no binary assets. GitHub automatically exposes its generated Source code (zip) archive for the tag; GitHub also exposes its standard Source code (tar.gz) archive. No EXE, installer, model asset, database, API key or audio file is included.

To publish a later release, use the next semantic version tag, such as v1.0.1.
