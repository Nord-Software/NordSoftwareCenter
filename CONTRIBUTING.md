# Contributing

Nord Software Center has two development paths: the isolated NordOS
application, **Nord Software**, and the inherited Linux provider backend.
For the native build, use the staged Nord Toolkit SDK and toolchain in
the [Forge workspace](https://github.com/serjykalstryke/NordOS/blob/main/docs/DEVELOPMENT.md). See
[NordOS integration](docs/NORDOS.md) for package construction.

For a bug report, include the app version, runtime (native NordOS or transitional Linux), software
source, installation scope and visible error. Remove personal paths or other
private details from logs. Do not attach credentials.

Before submitting a change:

1. Run `python3 tests/test_backend.py -v`, `python3 tests/test_search.py -v`, `python3 tests/test_details.py -v`, `python3 tests/test_discover.py -v`, `python3 tests/test_debian_catalog.py -v` (requires `gir1.2-appstream-1.0`), `python3 tests/test_catalog_icons.py -v`, `python3 tests/test_packaging.py -v`, and `python3 tests/test_management.py -v`.
2. If touching Debian transactions, run
   `dbus-run-session -- python3 tests/test_packagekit_protocol.py -v` with
   `python3-gi`, `dbus` and `libpackagekit-glib2-18` installed.
3. Build native UI changes against the staged Nord Toolkit SDK and check
   the affected flow. `-DAPP_CENTER_BUILD_NATIVE_TEST=ON` builds inventory, details, home, asynchronous-icon, management, search and settings headless checks. These use isolated preference files.
4. Use the native package builder for NordOS, and test installation and
   publication in a disposable [Forge VM](https://github.com/serjykalstryke/NordOS/blob/main/implementations/nordos-independent/tests/software-lifecycle.md).
5. Test inherited provider mutations on a disposable Debian 13 system.
   Distinguish fixture and protocol checks from real package operations.

Preserve existing license notices. New project code uses BSD-3-Clause. Keep
commits focused, and explain the user-visible change and relevant validation.
