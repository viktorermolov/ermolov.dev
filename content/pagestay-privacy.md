---
title: "Pagestay Privacy Policy"
description: "Pagestay keeps your notes and the addresses of the pages they are attached to on your device. It has no account, no sync, no AI and no analytics."
date: 2026-12-02
url: "/pagestay/privacy/"
layout: "legal"
schemaType: "WebPage"
---

Pagestay is a Chrome extension that keeps notes in the browser's side panel. A note can be global or attached to a site or a single page. This policy explains what Pagestay handles and where that data goes. The short version: **your notes, the addresses they are attached to and your settings stay on your device. Pagestay has no account, no sync, no AI and no analytics.**

## What Pagestay stores

All of the following is kept in your browser's local extension storage (`chrome.storage.local`) on your computer:

- **Your notes:** the text you write, with titles, folders and tags, and when each note was created and changed.
- **Where a note is attached.** A site note stores the site's host name (for example `example.com`). Starting with Pagestay 1.0.2, a site note can also store its creation origin: the HTTP or HTTPS protocol and optional port, such as `http://localhost:3000`, for opening its site link. Matching still uses the host name, so different protocols and ports on that host share site notes. Older notes without an origin keep the `https://hostname` link fallback; no origin is automatically filled in for them. A saved origin is preserved in Pagestay JSON exports and imports. A page note stores the page address without its query string or fragment, unless you turn on “keep query” for that site. A rule note (Pro) stores the URL pattern you typed, such as `example.com/docs/*`. Pagestay stores an address or pattern for a note you attach to it. The one exception is the “keep query” switch, which remembers the host name of a site where you turned it on, even if no note is attached there.
- **Earlier versions and the trash:** up to 20 earlier versions of each note, and deleted notes for 30 days (you can turn the automatic emptying off in Options). When you import a file, Pagestay also keeps copies of the notes it replaced until you undo the import or start another one.
- **Unsaved text** (starting with Pagestay 1.0.3): while you type, Pagestay writes a copy of the note you are editing (its title, text and where it is attached) on every keystroke, so the text survives if the panel closes before it is saved. The copy is removed once the note is saved or you discard the changes. If the text could not be saved, the copy is kept until Pagestay saves it the next time the panel opens or an export or backup runs. Text that still cannot be saved then stays stored until you recover it in the panel.
- **Your settings:** including your plan (free or Pro), the sites where you keep the query string and your backup schedule.
- **A local error log** for troubleshooting: error messages with the time they happened. You can copy it from the options page. Pagestay never sends it anywhere.

Pagestay does **not** save your browsing history, the pages you visit without writing a note, or the content of web pages. It has no content scripts and no access to page content.

## Why Pagestay needs its permissions

Installing Pagestay shows no permission warning: the Active tab access below works only for a tab where you click the Pagestay button, and the two permissions that let Pagestay follow your tabs or write files are optional and are requested only when you turn on the feature that uses them.

- **Side panel:** to show the notes panel.
- **Storage and unlimited storage:** to keep your notes on your device without a size cap.
- **Active tab:** when you click the Pagestay button (or press its keyboard shortcut), Chrome lets Pagestay read the address of that one tab, for that visit only, so the panel can show that page's notes and a note can be attached to that page or site. It ends when the tab goes to another site or subdomain.
- **Alarms:** to run scheduled backups and to empty the trash after 30 days, unless you turn that off.
- **Offscreen:** used only by scheduled backups, to wrap a backup file for saving. It shows no warning at install and reads no web page.
- **Tabs (optional):** requested when you choose “Enable page notes”. It lets Pagestay see the address of any tab you are on (Chrome words this permission as “Read your browsing history”), so the panel can keep following you between tabs and sites without another click, and the toolbar badge can show that a note exists for the current page or site. Pagestay uses tab addresses on your device only, to find your notes, and does not store or send them.
- **Downloads (optional):** requested when you turn on scheduled backups. It lets Pagestay save backup files to your Downloads folder.

## Sharing and selling

### Network requests and $2 checkout (Pagestay 1.0.1 and later)

No network requests, except a one-time check when you activate Pro and an eligibility check when you start the $2 upgrade.

The $2 eligibility check sends your email, target product and attempt ID to the developer’s license service, hosted by Cloudflare. The Worker keeps a temporary checkout association containing the email hash, product, Stripe Checkout Session ID and checkout URL for up to 35 days from the start of the attempt.

The Worker sends your normalized email to Stripe to create the upgrade Checkout Session; Stripe handles checkout and payment under its own privacy policy.

### Data use (all versions)

Your notes, addresses, settings and history are not shared with Cloudflare or Stripe. Purchase and activation data is handled by those service providers as described here. Your data is never sold, used for advertising, or used to determine creditworthiness. The developer has no access to your notes or to the addresses you attach them to.

The use of information received by Pagestay adheres to the [Chrome Web Store User Data Policy](https://developer.chrome.com/docs/webstore/program-policies/policies), including the Limited Use requirements.

## Your control

- Edit, delete or restore any note at any time. Emptying the trash deletes its notes permanently.
- Export all your notes as JSON or Markdown. To restore or transfer them, import a Pagestay JSON export. Export and restore are always free, with or without Pro.
- Scheduled backups are files saved to your own computer. They are never uploaded.
- Turning off scheduled backups removes the permission to save files.
- Uninstalling Pagestay also removes the permission to read tab addresses.
- To have your purchase records (the hash and the payment ID) deleted from the license service, email [viktor@ermolov.dev](mailto:viktor@ermolov.dev) from the address you paid with. They are not deleted automatically. After they are deleted, that email can no longer be used to activate Pro, so keep your Stripe receipt if you want proof of purchase.
- Uninstalling Pagestay removes all of its stored data from your browser. Backup files you saved stay where they are until you delete them.

## Pro purchase and activation

Pagestay has a free plan and an optional Pro plan: $4.99, paid once. Pro is also sold together with Clipstay for $6.99, and Pagestay Pro owners can add Clipstay Pro for $2, through a link shown inside Pagestay. The free plan includes unlimited notes, page and site notes, autosave, revisions, trash and export.

- **Payment is accepted by Sold through Link, LLC**, an affiliate of Stripe, as merchant of record, on a Stripe-hosted page that opens in a new browser tab, outside the extension. Link and Stripe collect your name, email address, billing address and card or other payment details to take the payment, calculate and pay taxes, and prevent fraud, under [Link's privacy policy](https://link.com/privacy) and [Stripe's privacy policy](https://stripe.com/privacy). I can see your name, email address, billing address and the payment details Stripe shows a seller (such as amount, country, and card brand and last four digits) in my Stripe account. If checkout asks for, and you give, other order details, such as a phone number, a shipping address or a tax ID, Link may share them with me under its terms. At checkout, Stripe shows an optional question, "How did you hear about this?"; if you answer, I can see your choice with the payment details in my Stripe account and use it only to see which channels bring buyers, and it is not sent to or stored in the extension. I never see or store full card numbers. Pagestay itself never sees any payment information.
- **Activation sends one request.** In Options, under Plan, you enter the email address you paid with and press Activate. Pagestay then sends **only that email address, and the name of the product (“pagestay”)** to a small license service run by the developer (a Cloudflare Worker, shared with Clipstay), which answers yes or no. If the answer is yes, Pro is switched on locally in your browser. The email address is not saved in the extension.
- **What the license service stores.** The developer's license service (a Cloudflare Worker, shared with Clipstay) stores an unsalted SHA-256 hash of your normalized purchase email (a one-way function, but one that could be matched against a list of known email addresses), per product, together with Stripe payment IDs, so that activation and refunds can work. The email address itself is not stored by the service; it stays with Stripe. Each payment has its own record of the licenses it covers. After a full refund, that payment can no longer be used to activate Pro. If no other unrefunded payment covers the license, its license entry is deleted. The payment record and a refund marker remain without expiry, so a late or repeated notification of the refunded payment cannot switch Pro on again. They contain the Stripe payment ID and, where one was recorded, the email hash; a refund marker for a payment with no known license record can contain only the payment ID. You can have these records removed on request (see “Your control”). A separate replay-prevention marker containing only an opaque HMAC ID and the attempt start time is kept without expiry. No device identifiers or license keys are used.
- **Network checks happen only when you activate Pro or start the $2 upgrade, never in the background.** Your notes, addresses, settings and history are never sent for activation or upgrade eligibility. The service sees your IP address like any web server and uses it only to limit repeated requests, as described under Legal basis.
- To use Pro on another computer, enter the same email there.
- Refund terms are on the [Pro refund policy](/pagestay/refunds/) page.

## Who is responsible

Pagestay is made by me, Viktor Ermolov, an individual based in the United States. I am the controller of the personal data described in this policy. Contact: [viktor@ermolov.dev](mailto:viktor@ermolov.dev).

## Legal basis

Your notes and settings stay on your device, and I never receive them. For the data that does leave your device:

- **Activation, the $2 upgrade and Pro licensing** (your purchase email, its hash and payment IDs): to provide the Pro purchase you asked for (performance of a contract, Article 6(1)(b) GDPR and UK GDPR).
- **Refunds, fraud prevention and rate limiting** (payment and refund records, and your IP address, used only to count activation requests in a 60-second window, through Cloudflare's rate limiting, so that repeated requests can be limited; I never write it to my own storage): legitimate interests in handling refunds correctly and protecting the license service from abuse (Article 6(1)(f)).
- **Optional checkout question** (your answer to "How did you hear about this?", if you give one): legitimate interests in seeing which channels bring buyers (Article 6(1)(f) GDPR and UK GDPR). You do not have to answer, the purchase works without an answer, and you can object (see "Your rights").
- **Purchase records:** to meet tax and accounting obligations (Article 6(1)(c)). For Managed Payments purchases, Stripe is the controller of the payment data it processes to complete the purchase and handle support, refunds and disputes, under [Stripe's privacy policy](https://stripe.com/privacy) and [Link's privacy policy](https://link.com/privacy).

## How long data is kept

- Temporary checkout records for the $2 upgrade are kept only as long as needed to complete that checkout, and then deleted automatically.
- Purchase and refund records (the email hash and Stripe payment IDs) are kept for as long as the purchase lets you activate Pro, so that activation and refunds keep working, or until you ask me to delete them (see Your control). After they are deleted, Pro can no longer be activated with that email.
- Stripe keeps payment records under its own retention rules.
- The optional checkout answer stays with the Stripe payment record. I do not copy it into any other system or database, and I use it only for channel counts, which do not identify you.
- Everything stored in your browser stays until you delete it or uninstall Pagestay.

## Transfers outside your country

The license service runs on Cloudflare, and payments are handled by Stripe. Both process data in the United States and other countries. For personal data from the EEA, the UK or Switzerland, each relies on the following safeguards:

- **Cloudflare** is certified under the EU-U.S. Data Privacy Framework, its UK Extension and the Swiss-U.S. Data Privacy Framework ([certification](https://www.dataprivacyframework.gov/participant/5666)), and its [Data Processing Addendum](https://www.cloudflare.com/cloudflare-customer-dpa/) also includes the EU standard contractual clauses.
- **Stripe** (Stripe, LLC) is certified under the same three frameworks ([certification](https://www.dataprivacyframework.gov/participant/10014), [Stripe Data Privacy Framework Policy](https://stripe.com/legal/data-privacy-framework)), and its Data Transfers Addendum adds other transfer mechanisms in case it can no longer rely on them.

You can ask me for more information about these safeguards at [viktor@ermolov.dev](mailto:viktor@ermolov.dev).

## Your rights

If you are in the EEA, the UK or Switzerland, you have the right to access your personal data, have it corrected or erased, restrict its processing, receive it in a portable format, and object to processing based on legitimate interests. To use these rights, email [viktor@ermolov.dev](mailto:viktor@ermolov.dev). You can also complain to a data protection authority: in the UK, the [Information Commissioner's Office](https://ico.org.uk/make-a-complaint/); in the EU, the authority in the country where you live or work.

## California residents

If you buy Pro, I collect identifiers (your name and purchase email, through Stripe, and a hash of the email in the license service), your billing address, and commercial information (purchase and refund records), and, if you give it, your optional answer to the checkout question "How did you hear about this?" (other information you provide at checkout), from you and from Stripe, for the purposes described above. If you only use the free version, no personal information is collected.

I do not sell or share personal information, as those terms are defined in the California Consumer Privacy Act.

You have the right to know what personal information is collected about you, to have it deleted, and to have it corrected. You will not be treated differently for using these rights. To make a request, email [viktor@ermolov.dev](mailto:viktor@ermolov.dev).

## Children

Pagestay is not directed to children under 13, or under 16 in the EEA and the UK.

## This website

This policy covers the Pagestay extension. Pagestay has no analytics, has no connection to the ermolov.dev website and sends nothing to it. The website, including this page, uses Cloudflare Web Analytics to measure visits and page performance, and Google Analytics 4 (measurement ID G-CV3FSD2MY4) to measure page views, including campaign parameters in the page address, and clicks on links to the Clipstay and Pagestay Chrome Web Store listings (which link and where on the page). How the website handles visits, including when Google Analytics is not loaded, is described in the [ermolov.dev privacy policy](/privacy/).

## Changes and contact

Last updated: December 2, 2026. Changes to this policy will be posted on this page with a new "last updated" date.

Questions: [viktor@ermolov.dev](mailto:viktor@ermolov.dev).
