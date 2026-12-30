#!/bin/sh
# Copies from node_modules the libraries and fonts that ship inside the skill.
# To update one: change its version in package.json, run npm install, this script and the tests.
set -e
cd "$(dirname "$0")/.."
N=node_modules; B=skill/grifo/assets/libraries; F=skill/grifo/assets/screen-fonts; L=skill/grifo/licenses
mkdir -p $B $F $L
cp $N/marked/lib/marked.umd.js $B/marked.js
cp $N/dompurify/dist/purify.min.js $B/dompurify.js
cp $N/@highlightjs/cdn-assets/highlight.min.js $B/highlight.js
cp $N/mermaid/dist/mermaid.min.js $B/mermaid.js
cp $N/pdfmake/build/pdfmake.min.js $B/pdfmake.js
cp $N/docx/dist/index.iife.js $B/docx.js
cp $N/roughjs/bundled/rough.js $B/rough.js
cp $N/katex/dist/katex.min.js $B/katex.js
cp $N/marked/LICENSE $L/marked.txt
cp $N/dompurify/LICENSE $L/dompurify.txt
cp $N/@highlightjs/cdn-assets/LICENSE $L/highlight.txt
cp $N/mermaid/LICENSE $L/mermaid.txt
cp $N/pdfmake/LICENSE $L/pdfmake.txt
cp $N/docx/LICENSE $L/docx.txt
cp $N/roughjs/LICENSE $L/rough.txt
cp $N/katex/LICENSE $L/katex.txt
cp $N/@fontsource/virgil/LICENSE $L/OFL-virgil.txt
V=@fontsource-variable
cp $N/$V/figtree/files/figtree-latin-wght-normal.woff2 $F/figtree.woff2
cp $N/$V/figtree/files/figtree-latin-wght-italic.woff2 $F/figtree-italico.woff2
cp $N/$V/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2 $F/jetbrains-mono.woff2
cp $N/@fontsource/virgil/files/virgil-latin-400-normal.woff2 $F/virgil.woff2
chmod 644 $B/* $F/* $L/*
echo "Libraries copied."
