# P4 max builds

The three ESP32-P4 chip-revision builds of the max config, each with its own packages, built by the workflow
"Max builds" (`.github/workflows/max-builds.yml`) on a self-hosted runner: `scripts/build.py` stages `config/` in
that machine's ESPHome device builder and queues the compiles of `config/esp32-p4-max-rev3.yaml`, `-rev1.yaml`,
`-rev0.yaml` there one after the other (the builder runs one compile at a time), copies the results here, commits
and pushes. Start it in the Actions tab ("Run workflow"; input `builds`: which builds and their order, comma
separated, default `rev3,rev1,rev0`) or with `gh workflow run max-builds.yml -f builds=rev3,rev1,rev0`.

| Folder | Chip revision | Differs from rev3 |
|---|---|---|
| esp32-p4-max-rev3 | v3.0 and newer | - |
| esp32-p4-max-rev1 | v1.0 up to below v3.0 | engineering sample, min revision 1.0, PSRAM 200 MHz, no HW ECDSA verify |
| esp32-p4-max-rev0 | below v1.0 | engineering sample, flash 40 MHz, min revision 0.0, PSRAM 200 MHz, no HW ECDSA verify |

`config/.esp32-p4-max.yaml` is the one config; the three `config/esp32-p4-max-revN.yaml` hold only the values that
differ and include it. `languages/` beside it: the panel's language files, collected into every build (a changed
translation does not open a new round).

Per folder (the build folder layout the flasher reads):
- `build/firmware.factory.bin` (serial flash at 0x0), `build/firmware.ota.bin` (OTA / app partition)
- `build/partition_table/partition-table.bin`
- `build/packages/*.ipk` (the packages of this build), `install_order.json`, `packages.tree`
- `component_libs/manifest.json`
- `languages/`: `languages.json` and the panel's language files
- `build-info.json`: ESPHome fork commit, round (fork commit and config state: the builds that belong together), chip
  revision range of the image, the languages with the number of texts missing in this build, size and SHA-256 of every
  file

`BUILDS.json`: the fork commit and time of the last run; per build its packages, chip revision and the fork commit it
was built from (a run of only some builds keeps the others from their last run).
