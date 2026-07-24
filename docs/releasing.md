# Releasing

Releases are manual and maintainer-owned. No workflow publishes automatically.

1. Update `VERSION` and `CHANGELOG.md`.
2. Run the contract and skill validators.
3. Build and inspect the archive:

   ```sh
   python scripts/build_release.py --output dist
   python tests/test_release_archive.py
   ```

4. Commit the version change and wait for CI to pass.
5. Create an annotated `v<version>` tag.
6. Create a GitHub release and attach the ZIP and SHA-256 file.
7. Download the public assets and verify the checksum before announcing them.

Creating a tag or release is an explicit maintainer action, not part of normal CI.
