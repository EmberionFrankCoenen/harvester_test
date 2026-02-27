To install:

Follow the network tuning instructions from the VS20 software user manual.

Install GenTL producer. Use version 2.5 or earlier.

    https://assets-2.balluff.com/mvIMPACT_Acquire/2.5.0/
    
    mvGenTL_Acquire-x86_64-2.5.0.msi


Install UV:

    https://docs.astral.sh/uv/getting-started/installation/


Install packages with UV, navigate to the root-directory, e.g. ../GIT/harvester_test (NOT: ../GIT/harvester_test/src/harvester_test !!)

    uv sync


Locate mvGenTLProducer.cti, likely under:

    C:\Program Files\MATRIX VISION\mvIMPACT Acquire\bin\x64

Copy-paste the file location to cli_path in main.py (line 10)

To run, again from the root-directory:

    uv run harvester-test


Note: it may fail a few times. For some reason, harvesters with mvImpact is a bit buggy.