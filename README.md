# Nord Software Center

**Unified software discovery, installation and management for NordOS.**

Nord Software Center is the graphical software-management
application being developed by Nord Software.

Its purpose is to present a coherent software catalog and
management experience regardless of the execution environment
or package technology used by an application.

Users should be able to discover, install, update and remove
software without manually managing its underlying runtime.

## Project origin

Nord Software Center was established on December 2, 2026,
from the complete main-branch history of
[Cutefish App Center](https://github.com/serjykalstryke/cutefish-app-center).

The initial source revision is:

    4c04ae436498c394226b8f33d227150342fe0747

Cutefish App Center remains a separate community project.

Its development and potential adoption by Cutefish are
independent of Nord Software Center.

The projects may continue to share useful open-source work
while their respective platform requirements evolve.

## Current implementation

The NordOS application is called **Nord Software**. Its C++20 frontend
uses Nord Toolkit and SoftGlass. The native `nord-software` package
runs in an isolated NordOS application session and reads installed
applications through the Nord User API.

| Mode | What it supports |
| --- | --- |
| Native NordOS | Installed application discovery through the Nord User API; native packaging and deployment through Thor and Heimdall |
| Transitional Linux | The inherited Python backend and Debian, Flatpak, Snap and AppImage providers |

The native build does not expose the full set of inherited providers.
Nord Software does not authorize privileged operations itself.

## Target NordOS architecture

Nord Software Center will become the graphical frontend
for NordOS software distribution and management.

Its long-term responsibilities include:

- Discovery of native Nord applications.
- Discovery of applications targeting supported Nord Subsystems.
- Unified application installation and removal.
- Management of application dependency requirements.
- Presentation of available application updates.
- Integration with registered application identities.
- Review of software sources and publisher information.
- Clear presentation of installation and permission requirements.

Native package management, installation authority and system
update execution belong to the appropriate NordOS services.

Nord Software Center should consume their defined interfaces
rather than implement a separate privileged package-management
architecture inside the graphical frontend.

## Nord Subsystems

NordOS intends to manage foreign application environments
through dedicated, versioned Nord Subsystems.

These include:

- Nord Linux Subsystem.
- Nord Windows Subsystem.
- Nord Darwin Subsystem.

The eventual Software Center should present compatible software
without requiring users to manually assemble its execution
environment.

Native `.npkg` packaging is already in use for this application.
Integration with foreign subsystems remains under development.

## Building and testing

Use the [NordOS Forge development environment](https://github.com/serjykalstryke/NordOS/blob/main/docs/DEVELOPMENT.md) and its staged
Nord Toolkit SDK and Buildroot toolchain. The [native integration guide](docs/NORDOS.md)
covers the package build and links to the disposable VM test.

The CMake target remains `cutefish-app-center` for compatibility; this
is not the native package or application identity. The transitional
Linux installer can still use Cutefish package and service names.
Do not co-install that build alongside Cutefish App Center on a
production system.

See [validation](docs/VALIDATION.md) for tests and the preserved
[Cutefish README](README.Cutefish.md) for upstream history and legacy
instructions. The repository's backend workflow is present, but GitHub
Actions is currently disabled.

## Roadmap

- Expand the native catalog beyond installed applications.
- Integrate application management and dependencies through NordOS services.
- Adapt supported foreign software providers to managed Nord Subsystems.

## Related projects

- [NordOS](https://github.com/serjykalstryke/NordOS)
- [Nord Toolkit](https://github.com/serjykalstryke/NordToolkit)
- [Nord Framework](https://github.com/serjykalstryke/NordFramework)
- [Nord Files](https://github.com/serjykalstryke/NordFiles)

## License and attribution

Nord Software Center retains the original project's
BSD-3-Clause licensing, development history and attribution.

Cutefish App Center is a separate project and is not being
renamed or replaced by this repository.
