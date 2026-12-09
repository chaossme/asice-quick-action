# Security

Unpack ASiC-E extracts a container. It does not check the electronic signature, the certificate, or the timestamp. An extracted folder is not evidence that the signature is valid. Validate the original container with a signature application. See the README.

The unpacker refuses an archive that contains a path with `..`, an absolute path, a backslash, or a symbolic link, and it does not overwrite an existing folder. A failed extract is deleted.

Report a problem in a GitHub issue. Do not attach a document that contains personal data.
