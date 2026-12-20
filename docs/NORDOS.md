# NordOS integration

See [Current project state](PROJECT-STATE.md) for the capabilities, supported builds, and limits of this repository.

The native app is **Nord Software**. Its package and registration ID is
`nord-software`, and its bundle identifier is `org.nordos.software`. The
legacy CMake target `cutefish-app-center` still builds the binary. The
package builder installs it in the native bundle under its Nord name.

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
