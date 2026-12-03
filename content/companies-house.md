---
title: "UK Companies House actor"
name: "UK Companies House"
description: "An Apify actor that looks up UK company profiles, officers and persons with significant control (PSC) from the Companies House Public Data API. $0.004 per company returned."
tagline: "UK company profiles, officers and PSC from the public register, on Apify."
lede: "An Apify actor that looks up UK companies on the Companies House public register. For each company it returns the profile and, if you want them, its officers and persons with significant control (PSC). You bring your own free Companies House API key."
date: 2026-11-30
weight: 4
url: "/companies-house/"
type: "project"
schemaType: "WebPage"
store: "Apify Store"
status: "live"
storeURL: "https://apify.com/vermolov/companies-house?utm_source=ermolov.dev&utm_medium=referral&utm_campaign=companies-house"
ctaLabel: "Open on the Apify Store"
ogImage: "og/og-companies-house.png"
ogImageAlt: "UK Companies House: UK company profiles, officers and PSC from the public register, on Apify."
---

*This actor is not affiliated with or endorsed by Companies House or the UK Government.*

It is for looking up specific UK companies, or searching the register by name, and getting the records back as structured data instead of copying them from the register by hand.

## What you get

- One result per company: the company profile, its officers (directors and secretaries) and its persons with significant control, as the [Companies House Public Data API](https://developer.company-information.service.gov.uk/) returns them.
- Only fields of the public register. The actor does not add emails, phone numbers, social profiles or any other data from other sources.
- Lookups that fail come back as error rows and are not charged the per-company price.

## What you enter

- Company numbers or names. A name resolves to the top search hit.
- Or a search by name, up to 200 matches (20 by default).
- Whether to include officers and PSC. Both are on by default.
- Your own Companies House API key. It is required, and you can get one free from the [Companies House Developer Hub](https://developer.company-information.service.gov.uk/). You enter it in a secret field.

## Price

$0.004 per company returned and $0.00005 per run start, charged by Apify per event. Lookups that fail are not charged the per-company price. The current price is always on the [Apify Store page](https://apify.com/vermolov/companies-house?utm_source=ermolov.dev&utm_medium=referral&utm_campaign=companies-house).

## Limits

Companies House allows 600 requests in any 5 minutes per application. The actor stays within that limit, waits when the API asks it to and does not use several keys to go faster, so large runs take longer.

## Data and privacy

The data comes from the Companies House public register, which is published under the Companies Act 2006. Usual residential addresses and full dates of birth are not on the public register, so the actor never receives them. I keep no copy beyond the run's dataset, which is stored in your Apify account; how long it is kept there is up to you.

If you store or combine the personal data of officers or PSC that you get, you are the controller of that processing under UK GDPR and need your own lawful basis. The full privacy note is on the Apify Store page.

If your personal data appears in results from this actor and you have a question or request about it, write to viktor@ermolov.dev.
