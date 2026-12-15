#!/bin/bash
# Usage: ask-live.sh <outfile> <question>
OUT=${1:-/tmp/answer.txt}
Q=${2:-"Solve question 16 part (a)(i) step by step: the popcorn kernel question. Photographs show a kernel just before popping and at maximum height, 83 ms apart. Determine the maximum height after popping (2 marks)."}
BODY=$(jq -n --arg q "$Q" '{href:"/papers/wph11-2020-jan-solved.pdf",qpHref:"/qp/wph11-2020-jan-qp.pdf",msHref:"/ms/wph11-2020-jan-ms.pdf",code:"WPH11/01",session:"January 2020",mode:"solved",currentPage:8,messages:[{role:"user",content:$q}]}')
curl -sN --max-time 70 "https://solved-papers.vercel.app/api/assistant" \
  -H "Content-Type: application/json" \
  -H "referer: https://solved-papers.vercel.app/" \
  -H "sec-fetch-site: same-origin" \
  -d "$BODY" -o "$OUT"
echo "--- bytes: $(wc -c < "$OUT") ---"
