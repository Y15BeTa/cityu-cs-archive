#!/bin/sh
cd "$(dirname "$0")" || exit 1
shasum -a 256 -c SHA256SUMS
