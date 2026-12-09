# Rozbaliť ASiCE: Finder Quick Action for ASiC-E containers

A macOS Finder Quick Action that unpacks an **ASiC-E** (`.asice`) e-signature container into a folder next to it and opens that folder.

## What is ASiC-E?

ASiC-E (Associated Signature Container Extended) is a ZIP-based container format defined by ETSI. It is used across the EU for qualified electronic signatures and seals, for example in documents you download from **slovensko.sk** ("Stiahnuť na právne účely"). macOS does not open `.asice` files out of the box because it does not treat them as ZIP archives. This Quick Action simply unpacks the container with the built-in `ditto` tool so you can see the files inside.

Supported extensions (case-insensitive): `.asice`, `.asics`, `.sce`, `.scs`, and also plain `.zip`.

## Installation

**Option A: double-click the workflow**

1. Double-click `Rozbaliť ASiCE.workflow`.
2. macOS asks whether to install the Quick Action. Click **Install**.

**Option B: run the installer**

```bash
bash install.sh
```

The script copies the workflow to `~/Library/Services/`. If a copy is already there, it is moved aside with a `.backup-<date>` suffix instead of being overwritten.

## Usage

1. In Finder, select one or more `.asice` files.
2. Right-click and choose **Quick Actions → Rozbaliť ASiCE** (you may need to look under **Quick Actions → Customize…** or **Services** the first time).
3. For each container, a folder with the same name (without the extension) is created next to it and opened in Finder.

If a folder with that name already exists, a suffix is added (`-1`, `-2`, …), so nothing is ever overwritten. Files with other extensions are ignored. If a file cannot be unpacked, no folder is left behind and a warning is shown.

## Note: the signature is not verified

This Quick Action only unpacks the container. It does **not** check whether the electronic signature is valid. To verify signatures, use an application such as [DigiDoc4](https://apps.apple.com/app/digidoc4/id1370791134) or the EU [DSS demonstration web app](https://ec.europa.eu/digital-building-blocks/DSS/webapp-demo/validation).

## Requirements

- macOS with Automator / Finder Quick Actions (macOS Monterey or later recommended).
- No extra software needed. It uses only `ditto`, which ships with macOS.

## License

[MIT](LICENSE) © 2026 Lukáš Minár

---

## Slovensky

**Rozbaliť ASiCE** je rýchla akcia vo Finderi pre macOS. Rozbalí kontajner ASiC-E (`.asice`), čo je ZIP kontajner používaný v EÚ pre kvalifikované elektronické podpisy, napríklad pri dokumentoch zo **slovensko.sk**, do priečinka vedľa súboru a ten priečinok otvorí.

**Inštalácia:** dvakrát klikni na `Rozbaliť ASiCE.workflow` a potvrď **Install**, alebo spusti `bash install.sh`.

**Použitie:** vo Finderi klikni pravým tlačidlom na `.asice` súbor a zvoľ **Quick Actions → Rozbaliť ASiCE**. Ak priečinok s rovnakým názvom už existuje, pridá sa prípona `-1`, `-2` atď., takže sa nič neprepíše. Podporované sú aj `.asics`, `.sce`, `.scs` a `.zip`.

**Pozor:** akcia podpis **neoveruje**, iba rozbalí kontajner. Na overenie podpisu použi napríklad DigiDoc4.
