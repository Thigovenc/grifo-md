#!/bin/sh
# Builds docs/index.html: Grifo with the examples, ready to open in a browser or publish
cd "$(dirname "$0")/.." || exit 1
E=examples
python3 skill/grifo/scripts/build.py \
  $E/explore-nubank.md $E/how-spotify-works.md $E/explore-wikipedia.md $E/explore-full-stack-fastapi-template.md \
  $E/explore-coffee-supply-chain.md $E/order-platform.md $E/launch-plan.md \
  -o docs/index.html --title Grifo --lang en \
  --summary $E/explore-nubank.summary.md --architecture $E/explore-nubank.architecture.json \
  --summary how-spotify-works.md=$E/how-spotify-works.summary.md --architecture how-spotify-works.md=$E/how-spotify-works.architecture.json \
  --summary explore-wikipedia.md=$E/explore-wikipedia.summary.md --architecture explore-wikipedia.md=$E/explore-wikipedia.architecture.json \
  --summary explore-full-stack-fastapi-template.md=$E/explore-full-stack-fastapi-template.summary.md \
  --architecture explore-full-stack-fastapi-template.md=$E/explore-full-stack-fastapi-template.architecture.json \
  --summary explore-coffee-supply-chain.md=$E/explore-coffee-supply-chain.summary.md \
  --architecture order-platform.md=$E/order-platform.architecture.json \
  --summary launch-plan.md=$E/launch-plan.summary.md
