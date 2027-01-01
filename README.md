# esp32-op4kos

The builds of [P4NOS](https://p4nos.vmzone.de), a firmware for ESP32-P4 touch panels (alpha): the configuration they are made from, the build script and the
finished files.

- **You want P4NOS on your board?** Use the [installer](https://p4nos.vmzone.de/flasher/). It takes the right files from here by itself. Do not flash
  `firmware.factory.bin` by hand: without the packages for your board the screen stays dark.
- **You want to change P4NOS and build it yourself?** Fork this repository and follow
  [Change it yourself](https://p4nos.vmzone.de/docs/build-environment.html).

## The three builds

One firmware for every board, one build for each group of chip revisions:

| Folder | Chip revision of the ESP32-P4 |
|---|---|
| `esp32-p4-max-rev0` | below v1.0 |
| `esp32-p4-max-rev1` | v1.0 up to below v3.0 |
| `esp32-p4-max-rev3` | v3.0 and newer |

Each folder holds:

| File | Content |
|---|---|
| `build/firmware.factory.bin` | the complete image for a serial flash, written at 0x0 |
| `build/firmware.ota.bin` | the firmware alone |
| `build/packages/` | the packages of this build, their install order and dependencies |
| `build/partition_table/partition-table.bin` | the flash layout |
| `component_libs/manifest.json` | the packages with their titles and settings, read by the installer |
| `languages/` | the panel's language files |
| `environment/` | the Python packages and ESP-IDF components used |
| `build-info.json` | source commit, chip revisions, and size and SHA-256 of every file |

`BUILDS.json` lists the builds, `c6/` holds the firmware for the ESP32-C6 coprocessor.

## The configuration

| Path | Content |
|---|---|
| `config/.esp32-p4-max.yaml` | the one configuration |
| `config/esp32-p4-max-revN.yaml` | only what differs between the chip revisions |
| `config/ws-esp32-p4-module-7inch-tab/` | packages, user interface and safe mode, for all boards in spite of its name |
| `languages/` | the sources of the panel's languages |
| `scripts/build.py` | prepares a build and collects its files |

What is where and how to change it: [Change the configuration](https://p4nos.vmzone.de/docs/configuration.html). It needs
[our ESPHome](https://github.com/p1ngb4ck/esphome), branch `dev`, installed as a whole; the official ESPHome cannot build it.

## Our own builds

The workflow `max-builds.yml` runs only in this repository, on our own build server. In a fork it is skipped: you build on your own machine. A pull request
does not start a build here.

Our builds are signed. With the [GitHub command line tool](https://cli.github.com), logged in:

```
gh attestation verify esp32-p4-max-rev1/build-info.json --repo p1ngb4ck/esp32-op4kos
```

`build-info.json` holds the SHA-256 of every other file. The signature shows that our workflow handed over exactly these files. It does not prove from which
source our server compiled them.

## More

- Packages for the panels: [esphome-packages](https://github.com/p1ngb4ck/esphome-packages)
- Source code: [esphome](https://github.com/p1ngb4ck/esphome), branch `dev`; coprocessor: [p4-c6-xbt](https://github.com/p1ngb4ck/p4-c6-xbt)
- All repositories at a glance: [Repositories](https://p4nos.vmzone.de/docs/repositories.html)
- Bugs: [P4NOS](https://github.com/p1ngb4ck/P4NOS/issues)

## License

- Our own work here, the configuration, the build script and the translations: MIT, see [LICENSE](LICENSE).
- Pictures in `config/` by others keep the licenses named in the `CREDITS.md` beside them.
- The finished firmware and packages contain ESPHome, whose C++ code is under the GPLv3, and other third-party code. Each part keeps its own license;
  [ATTRIBUTIONS.md](https://github.com/p1ngb4ck/esphome/blob/dev/ATTRIBUTIONS.md) lists them. Some emulator cores do not allow commercial use.
