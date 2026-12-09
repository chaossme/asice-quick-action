# Unpack ASiC-E

[![CI](https://github.com/chaossme/asice-quick-action/actions/workflows/ci.yml/badge.svg)](https://github.com/chaossme/asice-quick-action/actions/workflows/ci.yml)

Unpack ASiC-E is a macOS Finder Quick Action. It takes an ASiC container — the ZIP file a European electronic signature travels in — unpacks it into a new folder next to the file, and opens that folder.

You meet these files when a portal gives you a signed document instead of a loose PDF. On [slovensko.sk](https://www.slovensko.sk) that download is the control labelled "Stiahnuť na právne účely" (download for legal purposes). The same container is what [Autogram](https://github.com/slovensko-digital/autogram) and other eIDAS applications produce. macOS does not treat `.asice` as an archive, so a double-click does nothing useful. This Quick Action unpacks it with `ditto`, the tool Archive Utility uses, and leaves the original file where it is.

It does not check the signature. A folder of files is not evidence that anyone signed them.

## What an ASiC container is

An Associated Signature Container binds one or more files to a detached electronic signature, or to a time assertion, in a single ZIP file. The container is specified by [ETSI EN 319 162-1](https://www.etsi.org/deliver/etsi_en/319100_319199/31916201/01.01.01_60/en_31916201v010101p.pdf) (ASiC baseline containers). The European Commission lists it with the other eIDAS signature baselines (XAdES, CAdES, PAdES) on its [standards page](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467109093/Standards+and+specifications).

There are two kinds.

ASiC-S, the simple container, associates one file with one signature or one time assertion. Its extension is `.asics`, or `.scs` where a file system only allows three characters. The specification also allows `.zip` when a person is going to handle the container by hand. The media type is `application/vnd.etsi.asic-s+zip`.

ASiC-E, the extended container, associates one or more files with one or more signatures. Those signatures are either XAdES (XML) or CAdES (CMS). A later signature can be added without rewriting the earlier ones, which is why a government portal uses this form for a document that may be signed, timestamped, and then stored. Its extension is `.asice`, or `.sce` on a short file system. The media type is `application/vnd.etsi.asic-e+zip`.

The signature covers the bytes of the files inside the container. It does not cover a PDF that Preview has re-saved. If you open an extracted PDF, edit it, and save, those are different bytes, and the signature no longer applies to them. Keep the `.asice`. Validate that file. Use the extracted copies to read.

This tool does not open the older Slovak ZEP format. ZEP is not an ASiC container.

## What is inside

A typical ASiC-E with an XAdES signature looks like this:

```
decision.asice
├── mimetype                          application/vnd.etsi.asic-e+zip
├── decision.pdf                      a signed file
├── príloha.xml                       another signed file, if there is one
└── META-INF/
    ├── ASiCManifest001.xml           digest of each signed file
    └── signatures001.xml             XAdES signature over the manifest
```

`mimetype` sits at the root of the archive. When the container is packed the way the baseline profile describes, that entry is first and it is stored, not deflated, so the media type can be read without unpacking the rest of the ZIP. In the usual case, with no extra field on the local header, the type string starts at byte 38.

`META-INF` is the signature side of the container. It is not an attachment to throw away.

- `ASiCManifest*.xml` lists the signed files and the digest of each one. The signature is over this manifest, and the manifest is over the files. That is the link between a PDF and a signature.
- `signatures*.xml` holds an XAdES signature. A CAdES signature is a CMS object instead, usually `META-INF/*.p7s`.
- A timestamp token (`*.tst`) or an evidence-record manifest may be there as well, when the container was built to still be verifiable years later. Those files protect the signature material. They are not the document.

A real container from a portal can have one signed file or several, one signature or several, and names that do not match the example. The rule that matters is the one in the specification: the signed data and the signature files live in the same ZIP, and the manifest says which digest belongs to which file.

The unpacked folder still contains `META-INF`. That is deliberate. Deleting it does not make the PDF unsigned in any sense a validator would accept, and it does throw away the only copy of the signature you had outside the original container.

## Why macOS will not open it

A `.asice` file is a ZIP. Finder does not know that. macOS ships no type declaration for the extension, so Spotlight reports a dynamic type identifier rather than `public.zip-archive`. On the machine this was checked, a `.asice` file was `dyn.ah62d4rv4ge80c65mqrwu`. Archive Utility claims ZIP files by the ZIP type. It does not claim `.asice`, `.asics`, `.sce`, or `.scs`. Double-click asks which application to use, or does nothing useful.

Renaming the file to `.zip` and double-clicking it does unpack it. It is a bad habit. The extension is how a person, and a validator, recognises a signed container. This Quick Action leaves the original name and the original bytes alone and writes a new folder beside it.

## What the Quick Action does

1. You select one or more files in Finder and choose Quick Actions → Unpack ASiC-E.
2. The action keeps files whose extension is `.asice`, `.sce`, `.asics`, `.scs`, or `.zip`, in any letter case. Anything else is ignored. `.zip` is accepted because ASiC-S allows that extension for manual handling, and because some downloads arrive under it. A `.zip` that is not an ASiC container is still unpacked. This tool does not read `mimetype` to decide.
3. For each container it creates a new folder in the same directory, named after the file without the extension. `decision.asice` becomes `decision`. If that folder already exists, the name gets a suffix (`decision-1`, `decision-2`, …). An existing folder is never overwritten, including a folder that is a symbolic link.
4. Before it extracts, it lists the archive and refuses it when an entry is absolute, contains a `..` path segment, contains a backslash, or is a symbolic link. It also refuses an archive that would expand past 2 GiB or that contains more than 10,000 entries.
5. It extracts with `/usr/bin/ditto -x -k`, the same extractor Archive Utility uses. `ditto` keeps Unicode names that the macOS `unzip` mis-decodes.
6. If extraction fails, or a symbolic link shows up in the result, the new folder is deleted. A failed run does not leave a half-written folder behind.
7. It opens each new folder in Finder.

The same program can be run from a checkout, without installing the Quick Action:

```sh
bin/unpack-asice --no-open decision.asice
bin/unpack-asice --help
```

`--no-open` extracts and does not call `open`. The command exits 0 when every container was extracted, 1 when one of them was refused or could not be read, and 2 when none of the arguments was a container.

## What it does not do

- It does not validate a signature, a certificate, a qualified status, or a timestamp. Opening the PDF does not tell you who signed it, or whether the signature was valid on that day.
- It does not remove, repair, or re-pack the container. The `.asice` you were given is still the file to archive and to validate.
- It does not open ZEP, the older Slovak signed-document format.
- It does not merge into an existing folder, and it does not follow a symbolic link to decide where to write.

To check the signature, use a validator on the original container:

- [Autogram](https://github.com/slovensko-digital/autogram), from Slovensko.Digital
- [DigiDoc4](https://apps.apple.com/app/digidoc4/id1370791134)
- the European Commission [DSS demonstration](https://ec.europa.eu/digital-building-blocks/DSS/webapp-demo/validation)

## Installation

macOS Monterey or later. No extra software. The Quick Action uses `ditto`, which ships with macOS.

Download [Unpack-ASiC-E.workflow.zip](https://github.com/chaossme/asice-quick-action/releases/latest) from Releases, unzip it, double-click `Unpack ASiC-E.workflow`, and confirm Install.

Or, from a checkout of this repository:

```sh
bash install.sh
```

The script copies the workflow to `~/Library/Services/`. An existing copy is moved aside with a `.backup-<date>` suffix, not overwritten. If the earlier Quick Action named Rozbaliť ASiCE is installed, that copy is moved aside too, so Finder does not offer both.

A workflow downloaded from the internet is quarantined. `install.sh` clears the quarantine flag on the installed copy.

## Usage

1. In Finder, select one or more `.asice` files.
2. Right-click and choose Quick Actions → Unpack ASiC-E. The first time, it may be under Quick Actions → Customize, or under Services.
3. Each container gets a folder beside it, and that folder opens.

If the item does not appear, log out and back in. `install.sh` already asks the system pasteboard server to rescan services.

The action is offered for files in general, not only for `.asice`. macOS has no system type for that extension, so the service cannot advertise a precise one. Other extensions are ignored.

## Development

The script in `bin/unpack-asice` is the program. The workflow bundle is generated from it, because a Quick Action installed by double-click has to carry its own script.

```sh
python3 scripts/build_workflow.py
bash tests/run.sh
```

`tests/run.sh` checks the shell syntax, checks that the committed workflow matches the script, lints both property lists, and runs the extractor against synthetic containers: a normal ASiC-E with a Unicode name, a name collision, a non-container, a corrupt file, a path that escapes the archive, an absolute path, a symbolic link, and the size and entry limits. It needs macOS.

CI runs that script on `macos-latest`.

Do not edit `Unpack ASiC-E.workflow` by hand.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). A bug report does not need the document, and should not include it when the document contains personal data.

## Authors

Lukáš Minár.

This is not a Slovensko.Digital project. Autogram, linked above, is theirs.

## License

[MIT](LICENSE).

You can use, copy, modify, and ship this project, including in a commercial product. Keep the copyright notice and this permission notice in substantial copies. The software is provided as is, without warranty. The text is in [LICENSE](LICENSE).
