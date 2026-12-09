# Contributing

Issues and small pull requests are welcome.

The unpacker lives in `bin/unpack-asice`. The Finder workflow is generated from that script. Edit the script, then run:

```sh
python3 scripts/build_workflow.py
bash tests/run.sh
```

Do not edit `Unpack ASiC-E.workflow` by hand. The next generation will overwrite it, and CI rejects a workflow that has drifted from the script.

Do not attach a real signed document to an issue if it contains personal data. The file extension and the error text are enough.
