# NordOS integration

See [Current project state](PROJECT-STATE.md) for the capabilities, supported builds, and limits of this repository.

The native app is **AppTorv**. Its package and registration ID is
`nord-software`, and its bundle identifier is `org.nordos.software`. The
legacy CMake target `cutefish-app-center` still builds the binary. The
launcher and the app use the same display name from `data/branding.json`.

## Build a native package

Use sibling NordOS, NordToolkit, NordIcons and NordThor checkouts in the
[Forge workspace](https://github.com/serjykalstryke/NordOS/blob/main/docs/DEVELOPMENT.md). Stage the pinned SDK with `./forge sdk` from
NordOS before packaging. From NordSoftwareCenter, with the standard
sibling checkout layout:

```sh
../NordOS/implementations/nordos-independent/development/nord-dev \
    python3 scripts/build-native-package.py \
    --output-dir /path/to/artifacts --check-reproducible
```

This prepares a native artifact, not a live installation. See
`python3 scripts/build-native-package.py --help` for packaging options.
Use NordOS's [disposable software lifecycle test](https://github.com/serjykalstryke/NordOS/blob/main/implementations/nordos-independent/tests/software-lifecycle.md)
for a signed installation and publication trial.

## Runtime modes

The native NordOS package launches with `--native` and uses the Nord User
API to discover installed applications. Thor, Heimdall and the User API
own installation, publication and user registration respectively.

The inherited Linux build uses the Python provider backend. Its
Debian, Flatpak, Snap and AppImage integration is a separate path, not
a claim of provider support in the isolated native package. See the
[preserved upstream README](../README.Cutefish.md) and [source
documentation](SOURCES.md) for its background.

## Native catalog and installation

The Installed page uses the existing application discovery permission. In
a catalog-enabled session the Catalog page lists signed local packages with
their publisher, version, description and declared dependencies. Install
requests a protected review for an exact artifact through the User API.
AppTorv never receives a package path, an administrator credential, or
the compositor's review channel. The session supports one review. A new
session is needed to retry after a failed or interrupted review.

Use the [managed AppTorv trial](https://github.com/Nord-Software/NordOS/blob/main/implementations/nordos-independent/tests/managed-install.md#test-installation-from-apptorv)
with a matching NordOS checkout. The desktop must already have this native
AppTorv build. Ordinary desktop sessions continue to support Installed and
have no local offers.

For a host test use a native Nord Toolkit SDK and run

```bash
cmake -S . -B build-catalog -G Ninja -DAPP_CENTER_BUILD_NATIVE_TEST=ON \
    -DNordToolkit_DIR="$HOME/Development/Builds/NordToolkit/host-sdk/lib64/cmake/NordToolkit"
cmake --build build-catalog --target apptorv-catalog-smoke
python3 tests/catalog_fixture.py build-catalog/apptorv-catalog-smoke
```

The test clicks Install over a private User API test socket and checks both
successful and unsuccessful review responses. It never installs a package.
