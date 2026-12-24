# Flash by Johnson

![Flash icon](app/src/main/res/mipmap-xhdpi/ic_launcher.png)

Music player for Android and Windows. [Downloads](https://github.com/JohnsonLeoPatrick/Flash/releases)

Modified December 24, 2026. Flash changes branding, package IDs, update configuration and Windows installation behavior. The Android and desktop projects share this repository. External integrations may require separate credentials.

Based on [BitChord](https://github.com/kushagrasinghx/BitChord/tree/7fea3d11b6e76d142ff78ce36fd24034c820cac0) and [BitChord-PC](https://github.com/TeamBitChord/BitChord-PC/tree/36bc8d4d158772dfaee53840d02e828d2913e8a2) by Kushagra Singh and contributors. Distributed under [GPLv3](LICENSE). See UPSTREAM.md and desktop/README.md for upstream documentation.

## Updates

Flash checks [the latest stable GitHub release](https://github.com/JohnsonLeoPatrick/Flash/releases/latest) at launch and every six hours while running. Downloads use GitHub's published size and SHA-256 digest. Windows applies a verified installer when you quit Flash. Choose Install Now to restart immediately. Android requires system approval to install the APK.

Preview builds through v0.2 used temporary Android keys. Back up your data before uninstalling a preview to install v0.3. Keep the same release signing key for all future Android builds.

## Publishing a release

1. Increment the version name and Android version code in build.gradle.kts. Set the matching three-part version in desktop/desktop/package.json.
2. Run **Flash signed builds** on the trusted release commit. It uses the FLASH_STORE and FLASH_PASSWORD Actions secrets. The separate **Flash builds** workflow produces temporary debug APKs for development.
3. Verify the APK signer against the previous signed release. Attach both files to a draft GitHub release. For example, tag v0.4 uses Flash-v0.4.apk and Flash-0.4.0-win-x64.exe.
4. Verify both asset checksums and publish a regular release. Drafts and prereleases are skipped.

Android uses JDK 17 and the Android SDK. Windows uses Node 24 and pnpm in desktop/.
