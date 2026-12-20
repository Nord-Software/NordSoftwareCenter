# Nord Software: current capabilities

Nord Software is the native NordOS frontend in this repository. The native
package is named `nord-software` and starts explicitly in `--native` mode.
The CMake target is still `cutefish-app-center`; this is a build name,
not the app identity. The frontend uses Nord Toolkit and SoftGlass.

| Area | Native NordOS | Transitional Linux |
| --- | --- | --- |
| Installed apps | Discover registrations through the Nord User API | Inventory from the inherited provider backend |
| Catalog and sources | Installed apps are the established native workflow; a broader native distribution catalog is not established | Debian, Flatpak, Snap and AppImage adapters, with provider-specific behavior |
| Privileged operations | Thor and Heimdall own review and execution; the UI does not authorize them | Inherited host provider and authorization paths |
| Packaging | Native `.npkg` built using the Forge SDK and deployed in the NordOS test workflow | Inherited packaging and service names, with compatibility restrictions |

For current native work, use [the package build guide](NORDOS.md) and
[NordOS's disposable software test](https://github.com/serjykalstryke/NordOS/blob/main/implementations/nordos-independent/tests/software-lifecycle.md).
The [architecture guide](ARCHITECTURE.md) explains the provider split;
the [historical validation log](VALIDATION.md) records results for the
older implementation, not current native provider coverage.
