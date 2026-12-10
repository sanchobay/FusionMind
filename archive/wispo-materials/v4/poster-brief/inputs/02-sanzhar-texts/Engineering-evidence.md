# Engineering evidence

## Same-host offline reconstruction

Previously completed on the arm64 Mac, macOS 26.6.2 build 25G83. The rebuilt CPython 3.11.18 venv installed from 39 local wheels. pip check found no broken requirements. The original and rebuilt environment records were byte-identical. Policy v2 digest: 148c36c848406382d24bf31ee0e45e4ec3ead3ad16ec345c62eb80520c222f6c.

Two selected T-TUN-10 tests passed in each environment. Three paired synthetic runs matched their ordered input hashes, candidate CSV files and summary JSON files. These were disposable fixture repositories. Original records and hashes are under 05. This demonstrates repeatability for the exercised fixtures on the recorded host and OS. Full OS recovery and cross-platform repeatability remain undemonstrated. The TRD §7.3 same-host amendment awaits formal adoption.

## Artifact change detection

Previously verified on December 7 with a disposable copy of committed DEV run tier1-v1__dev__6ca812ce9ddd8d47. Both checks used the same verifier. One newline was then added to the copy's episode CSV.

    copy unchanged: exit=0 Internal payload hashes and summary verified.
    DEV copy edited: exit=2 payload hash mismatch: episodes.csv

Source: captured output from the earlier WISPO preparation session, summarized in the retained December 7 engineering report. The original DEV artifacts were untouched. The demonstration tests byte-level detection relative to a trusted manifest. Playback uses this already-recorded output.
