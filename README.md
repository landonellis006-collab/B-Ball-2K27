# B-Ball 2K27 — APK + Windows EXE packaging

The game remains a single HTML/Three.js source (`index.html`). Capacitor wraps it as an Android app; Electron wraps the same game as a Windows desktop app. The Android project, desktop entry point, app icons, and tagged-release workflow are included.

## Build locally

Requirements: Node.js 22+, npm, and an internet connection (Three.js loads from jsDelivr at runtime).

### Windows installer and portable EXE

On Windows, run:

```sh
npm ci
npm run package:win
```

The `release/` folder receives both an NSIS installer (`B-Ball-2K27-<version>-x64.exe`) and a portable executable. The installer offers a start-menu and desktop shortcut. Windows signing is not configured, so Windows SmartScreen may show its normal unsigned-app warning.

### Android APK

Install Android Studio / Android SDK platform 35 and JDK 21, then run:

```sh
npm ci --ignore-scripts
npm run android:debug
```

The installable, debug-signed APK is `android/app/build/outputs/apk/debug/app-debug.apk`. To build a release APK locally, set `ANDROID_KEYSTORE_PATH`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, and `ANDROID_KEY_PASSWORD`, then run `npm run android:release`. Keep the keystore private; never commit it. The generated release APK is under `android/app/build/outputs/apk/release/`.

The Android app launches in landscape. Native WebView builds also need an internet connection to load the Three.js CDN module.

## GitHub release packages

The workflow `.github/workflows/release.yml` builds the Windows installer + portable EXE and a signed release APK whenever a `v*` tag is pushed. It then attaches all three packages to a GitHub Release. For upgradeable Android releases, configure repository secrets `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, and `ANDROID_KEY_PASSWORD` with a persistent signing key. If those secrets are absent, CI generates an ephemeral signing key: that APK installs normally, but later versions cannot update it in place.

To build/publish a tagged release, create and push a version tag such as `v1.0.0` after the commit is on the desired branch. You can also download the packages from the workflow's Actions artifacts before a release is published.

## Packaging notes

- `npm run build:web` refreshes the Capacitor `www/` bundle from the canonical `index.html`.
- `npm run package:android` syncs that bundle into the native project.
- `python scripts/generate-icons.py` regenerates the Windows and Android launcher icons.
- Generated dependencies, web bundles, and build outputs are excluded by `.gitignore`.
