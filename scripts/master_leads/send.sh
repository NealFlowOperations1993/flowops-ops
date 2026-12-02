#!/bin/bash
# Send the Master Leads PDF via Brutus: to #cold-email (tagging Neal) and to Neal by DM.
# Usage: send.sh <pdf> <date label> [dm_text_file]
#   dm_text_file (optional): the day's positives + hot list, used as the DM text (Neal, Dec 2: Brutus DMs Neal the leads daily).
F="$1"; D="$2"; T="$3"
DM="Master Leads, updated ${D}."
[ -n "$T" ] && [ -f "$T" ] && DM="$(cat "$T")"
curl -sS -m 180 -X POST https://exaltisgroup.app.n8n.cloud/webhook/slack-send-file-v2-6d2e9f \
  -F "file=@${F};type=application/pdf" \
  --form-string "length=$(stat -c %s "$F")" \
  --form-string "filename=Master Leads ${D}.pdf" \
  --form-string "title=Master Leads · ${D}" \
  --form-string "channel=C0BRH7PBC14" \
  --form-string "user=U0AFMPD5CPM" \
  --form-string "comment=<@U0AFMPD5CPM> Master Leads, updated ${D}: positives to call, hot list, watch list, never-contact." \
  --form-string "dm_comment=${DM}"
