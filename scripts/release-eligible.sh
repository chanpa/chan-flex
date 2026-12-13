#!/usr/bin/env bash
set -eu
source "$(dirname "$0")/release-version.sh"
[[ $GITHUB_REF == refs/tags/* && ${GITHUB_REF#refs/tags/} =~ $stable ]]
[[ $GITHUB_REF_PROTECTED == true && -n $GITHUB_ACTOR ]]
[[ " $RELEASE_ACTORS " == *" $GITHUB_ACTOR "* ]]
