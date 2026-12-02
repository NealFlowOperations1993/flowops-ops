#!/bin/bash
# Send the Master Leads PDF to Neal (DM) and #cold-email (tagging Neal) via Brutus. Usage: send.sh <pdf> <date label>
F="$1"; D="$2"
curl -sS -m 180 -X POST https://exaltisgroup.app.n8n.cloud/webhook/slack-send-file-v2-6d2e9f \
  -F "file=@${F};type=application/pdf" \
  --form-string "length=$(stat -c %s "$F")" \
  --form-string "filename=Master Leads ${D}.pdf" \
  --form-string "title=Master Leads · ${D}" \
  --form-string "channel=C0BRH7PBC14" \
  --form-string "user=U0AFMPD5CPM" \
  --form-string "comment=<@U0AFMPD5CPM> Master Leads, updated ${D}: positives to call, hot list, watch list, never-contact." \
  --form-string "dm_comment=Master Leads, updated ${D}."
