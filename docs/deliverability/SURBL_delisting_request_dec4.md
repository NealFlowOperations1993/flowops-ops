# SURBL delisting request — drafted Dec 4, 2026

> **HOLD — do not submit (Dec 4).** The real SURBL removal form requires (Q10) an explanation of how the site "is not advertised using unsolicited messages by all senders, including affiliates, third parties, and you", plus (Q11) a published anti-unsolicited-email policy, full headers + body of a typical message, sending IPs, and whois proof. These domains do send cold email, so we cannot truthfully answer Q10; a false answer risks a refusal that makes later requests harder. Mitigation instead: links already moved to flowoperationsgroup.com (Dec 4); measure Outlook/M365/Yahoo placement per sender domain; if the listed domains junk there, shift their share to clean or new domains (Neal's call); listings can age off once reports stop.


**Status (checked Dec 4, 08:20 UTC via dns.google, control test.surbl.org = 127.0.0.254 OK):**
flowoperationsteam.com, getflowoperations.com and meetflowoperations.com return 127.0.0.64 = SURBL **ABUSE** list.
flowopsleadgen.com, flowoperations.org and tryflowoperations.com are not listed.

## How to submit (one request per domain)
1. Go to https://www.surbl.org/surbl-analysis and look up the domain.
2. If it shows as listed on ABUSE, use the removal request link on that result page.
3. Paste the text below, changing only the domain line. Use a contact email on a domain we control (not one of the listed ones).
4. Repeat for the other two domains. Re-check daily with `scripts/deliverability/dnscheck.py` (removals usually show within a day or two of approval).

(This session can't reach surbl.org — the network blocks it — and the form sends our contact details, so a person submits it.)

## Request text

> Domain: **<domain>**
>
> Hello SURBL team,
>
> We are FlowOperations (293 Cardiff Dr., Morganville, NJ 07751), a small marketing agency for home-improvement contractors. This domain is one of our Google Workspace business email domains. We'd like to ask for it to be reviewed for removal from the ABUSE list, and to tell you what we have changed.
>
> Our outreach is one-to-one B2B email to contractor businesses, using only the business email address each company publishes on its own website or Google Business listing. We never guess or buy addresses. Every address is verified before sending, and every email names our business, gives our postal address, and explains how to opt out (reply "stop"). Opt-outs and negative replies go on a permanent do-not-contact list that every upload is checked against.
>
> Changes made this week:
> - Open tracking and the shared third-party tracking domain were removed from every email.
> - First emails contain no links at all.
> - Volume is capped at about 30 emails per mailbox per day, and every campaign stops on reply.
> - Links in later emails point only to a page built for that recipient's own business.
>
> If there is a specific report or trap hit behind the listing, we'd be grateful for any detail so we can fix its cause.
>
> Thank you,
> Neal Thakkar, FlowOperations

## Honest expectations
- SURBL ABUSE lists domains seen in unsolicited bulk email. Cold outreach is exactly what it targets, so removal may be refused or the listing may return while these domains send cold email.
- **Most important fix on our side:** don't use a listed domain as the link domain in emails. The tool pages now load directly on brandable-toolbox-studio.lovable.app with no redirect (checked Dec 4). The planned switch of the tool links to getflowoperations.com would put a listed domain inside every follow-up. Use a clean domain that doesn't send cold email for the tools.
- **Candidate (checked Dec 4): flowoperationsgroup.com.** Spamhaus clean (team's check.spamhaus.org screenshot), SURBL not listed (control works), no MX (doesn't send email), and its A record (185.41.148.139) is the same Lovable host the tools use. URIBL unverified (it refuses public resolvers).
