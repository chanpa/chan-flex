#!/usr/bin/env bash
set -eu
number='(0|[1-9][0-9]*)'
[[ $GITHUB_REF =~ ^refs/tags/v$number\.$number\.$number$ ]]
[[ $GITHUB_REF_PROTECTED == true && -n $GITHUB_ACTOR ]]
[[ " $RELEASE_ACTORS " == *" $GITHUB_ACTOR "* ]]
