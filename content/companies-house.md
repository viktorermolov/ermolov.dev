---
title: "UK Companies House actor"
name: "UK Companies House"
description: "Get UK company profiles, directors, PSCs, filings and charges from the Companies House API. $0.004 per live company; a personal API key is optional."
tagline: "UK company profiles, officers and PSC from the public register, on Apify."
lede: "Get UK company profiles, directors and persons with significant control (PSC) from the Companies House public register. Add filing history or registered charges if you need them. The Apify actor uses a shared key by default, so you can get started without your own Companies House API key."
date: 2026-11-30
weight: 4
url: "/companies-house/"
type: "project"
schemaType: "WebPage"
store: "Apify Store"
status: "live"
storeURL: "https://apify.com/vermolov/companies-house?utm_source=ermolov.dev&utm_medium=referral&utm_campaign=companies-house"
ctaLabel: "Open on the Apify Store"
---

*This actor is not affiliated with or endorsed by Companies House or the UK Government.*

It is for looking up specific UK companies, or searching the register by name, and getting the records back as structured data instead of copying them from the register by hand.

## What you get

- By default, one result per company with the company profile, officers (directors and secretaries) and persons with significant control. You can also include filing history and registered charges (mortgages). The source is the [Companies House Public Data API](https://developer.company-information.service.gov.uk/).
- Only fields of the public register. The actor does not add emails, phone numbers, social profiles or any other data from other sources.
- Lookups that fail come back as error rows and are not charged the per-company price.

## What you enter

- Company numbers or names. A name resolves to the top search hit.
- Or a search by name, up to 200 matches (20 by default).
- Whether to include officers and PSC. Both are on by default.
- A personal Companies House API key is optional. Leave it blank to use the shared key, or get your own key from the [Companies House Developer Hub](https://developer.company-information.service.gov.uk/) and enter it in the actor’s secret input field.

## Price

Apify lists $0.004 per successfully returned live company, plus a $0.00005 Actor Start fee per run. Optional filing history and charges do not add a separate per-company fee. Failed or skipped lookups are not charged as company results. See the [Apify pricing page](https://apify.com/vermolov/companies-house/pricing) for current charges.

## Limits

The shared key is limited to 25 companies and 100 Companies House API requests per run. Optional sections use extra requests, and the shared rate limit can reduce the number of results. Your own key removes the shared-key caps, but Companies House rate limits and the actor’s search limits still apply.

## Data and privacy

The data comes from the Companies House public register, which is published under the Companies Act 2006. Usual residential addresses and full dates of birth are not on the public register, so the actor never receives them. I keep no copy beyond the run's dataset, which is stored in your Apify account; how long it is kept there is up to you.

If you store or combine the personal data of officers or PSC that you get, you are the controller of that processing under UK GDPR and need your own lawful basis. The full privacy note is on the Apify Store page.

If your personal data appears in results from this actor and you have a question or request about it, write to viktor@ermolov.dev.
