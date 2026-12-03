#!/usr/bin/env python3
"""Watch a test server log from a supplied byte offset until a completion marker.

Does not execute commands or start a server. Exits nonzero for FAIL_ assertions.
Usage: python3 ... LOG BYTE_OFFSET COMPLETION_MARKER
"""
import sys
import time

path, offset, marker = sys.argv[1], int(sys.argv[2]), sys.argv[3]
failed = []
external_auth_errors = 0
start = time.monotonic()
with open(path) as log:
    log.seek(offset)
    while time.monotonic() - start < 600:
        line = log.readline()
        if not line:
            time.sleep(.2)
            continue
        if '[Yggdrasil Key Fetcher/ERROR]: Failed to request yggdrasil public key' in line:
            external_auth_errors += 1
            print('EXTERNAL_AUTH_SERVICE_ERROR', line.strip(), flush=True)
            continue
        if 'FAIL_' in line or '/ERROR]' in line:
            failed.append(line.strip())
            print(line.strip(), flush=True)
        if marker in line:
            print(line.strip(), flush=True)
            print(f'SERVER_AUDIT_COMPLETED failures={len(failed)} external_auth_errors={external_auth_errors}', flush=True)
            sys.exit(bool(failed))
    print('TIMEOUT waiting for', marker)
    sys.exit(1)
