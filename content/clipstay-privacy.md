---
title: "Clipstay Privacy Policy"
description: "Clipstay keeps your clipboard history on your device. It never sends your clips anywhere and has no account or analytics."
date: 2026-12-02
url: "/clipstay/privacy/"
layout: "legal"
schemaType: "WebPage"
---

Clipstay is a Chrome extension that keeps a history of the text you copy in the browser. This policy explains what it handles and where that data goes. The short version: **your clips and settings stay on your device. Clipstay has no account and no analytics, and it never sends your clips anywhere.**

## What Clipstay stores

All of the following is kept in your browser's local extension storage (`chrome.storage.local`) on your computer:

- **Text you copy or cut on web pages**, with the time it was copied.
- **Your current clipboard text when you open the Clipstay popup**, if it is new and “Add clipboard when the popup opens” is enabled. Starting with Clipstay 1.1.4, this import requires capture to be active. This preserves import from other apps. The shared clipboard can also contain text from Incognito or a password manager; the normal popup cannot identify where that text came from. You can turn clipboard import off in Settings.
- **Your settings:** whether capture is paused, your list of excluded sites, whether Clipstay adds your clipboard when the popup opens and, starting with version 1.1, your plan (free or Pro).
- **The last clip you deleted, so that you can undo the delete within 5 minutes** (starting with version 1.1.1). Only one such clip is kept; deleting another clip replaces it. After 5 minutes it can no longer be restored, and it is removed the next time Clipstay saves a new clip, you open the popup or the browser starts, or right away when you undo or clear your history.
- **Optional names for pinned clips** (starting with version 1.1.3). These names are stored only on your device.
- **A few counters for a one-time rating reminder** (starting with version 1.1.2): when you installed or updated Clipstay, how many times you copied from the popup, and whether the reminder was shown. They stay on your device and are never sent anywhere.
- **Short fingerprints (hashes) of text copied on excluded sites, each with the time it was copied.** The text itself is never saved. The fingerprints only let Clipstay recognize and skip that text when you open the popup, and remove it if the popup picked it up at the same moment. Starting with Clipstay 1.1.5, up to 20 are kept; each is removed once something newer is captured or copied back from Clipstay. A similar fingerprint of the last capture, with its time, is kept to avoid saving the same copy twice.
- **Capture-state metadata** (starting with version 1.1.4): two revision counters, a fingerprint of the clipboard text read at Resume, and boolean markers for a new permitted page copy or saved-clip copy-back. The fingerprint contains the text length and a non-cryptographic hash after Clipstay's text-size limit is applied, not the raw clipboard text. These metadata stay on your device and are not included in clip exports or diagnostics. Their lifecycle is described below.
- **A local count of history-limit replacements and when they were planned.** It contains no clip text.
- **Local clip-history bookkeeping** (starting with version 1.1.4): separate per-clip recopy timestamps, so updating recency does not rewrite a clip's name or pinned state, and deletion markers containing a clip identifier and deletion time, so a delayed capture retry can recognize a deleted clip. These records contain no clip text. Recopy timestamps are removed with the clip where possible, and orphan entries are removed during later cleanup. Deletion markers become eligible for cleanup after 24 hours and are removed during a subsequent cleanup; this is separate from the five-minute Undo copy described above.
- **Free-history retention bookkeeping** (starting with version 1.1.4): a generation counter, a retained-history size boundary, a transition flag, and pending replacement records with clip identifiers and flags. These local records let new captures replace at most one oldest unpinned clip each without bulk-trimming existing or imported history. Pending records are removed when processed or no longer applicable; the retention state remains until updated or the extension is uninstalled. They contain no clip text. These separate bookkeeping records are not included in clip exports or diagnostics; exported clips still include their normal copy timestamps, including updated recopy times.
- **A local error log** for troubleshooting. An entry may include the website's domain name where an error happened. It never includes copied text.

Clipstay does **not** save the address of the page you copied from, your browsing history, or anything you did not copy.

## Page capture and the shared clipboard

Web-page capture skips copy and cut events from password fields, sites you add to the excluded list and Incognito pages. Clipstay does not request Incognito access.

Optional clipboard import is a separate path: opening the normal popup can save text left on your shared system clipboard. That text can come from Incognito, password managers or other apps. The popup cannot identify its origin. Turn off “Add clipboard when the popup opens” in Settings if you do not want that import.

### Resuming capture (Clipstay 1.1.4 and later)

Starting with Clipstay 1.1.4, pausing capture pauses web-page capture and popup clipboard import. Resume reads the current clipboard and saves its separate local fingerprint before enabling capture; read or storage problems are reported.

Popup import skips that unchanged text across popup closure and browser restart. Suppression ends when enabled popup import observes different or empty clipboard content, or Clipstay processes a new permitted page copy or saved-clip copy-back. An identical external-app recopy is indistinguishable from leaving the clipboard unchanged: first let a normal popup observe different or empty content. There is no timer that later imports unchanged text.

The fingerprint has no time-based expiry. The popup import check clears it after observing changed or empty content or a processed-copy marker; a later Resume replaces it. A permitted copy can therefore end suppression before the stored fingerprint is cleared by the next enabled popup import check. Revision counters remain. Obsolete boolean markers are removed on a best-effort basis; inert older markers may remain without time-based expiry. Uninstalling Clipstay removes this local extension data.

Clipboard reads and capture changes are not atomic. This safeguard concerns the text observed at Resume, not everything ever copied while paused, and it does not identify where clipboard text came from.

## Why Clipstay needs its permissions

- **Read and change data on all websites:** to notice when you copy or cut text on a page. Clipstay reads only the text you copy, at the moment you copy it. It also uses this access to start working in tabs that were already open when it was installed or updated.
- **Read data you copy and paste:** to add your current clipboard text when you open the popup, unless you turn that off in Settings. Starting with Clipstay 1.1.4, Resume also reads the current clipboard to establish its suppression fingerprint, even when automatic popup clipboard import is turned off.
- **Modify data you copy and paste:** to put a saved item back on your clipboard when you click it.
- **Storage and unlimited storage:** to keep your history on your device without a size cap.
- **Scripting:** to start capture in already-open tabs after installation or an update.

## Sharing and selling

### Network requests and $2 checkout (Clipstay 1.1.3 and later)

No network requests, except a one-time check when you activate Pro and an eligibility check when you start the $2 upgrade.

The $2 eligibility check sends your email, target product and attempt ID to the developer’s license service, hosted by Cloudflare. The Worker keeps a temporary checkout association containing the email hash, product, Stripe Checkout Session ID and checkout URL for up to 35 days from the start of the attempt.

The Worker sends your normalized email to Stripe to create the upgrade Checkout Session; Stripe handles checkout and payment under its own privacy policy.

### Data use (all versions)

Your clips, settings and history are not shared with Cloudflare or Stripe. Purchase and activation data is handled by those service providers as described here. Your data is never sold, used for advertising, or used to determine creditworthiness. The developer has no access to your clips.

The use of information received by Clipstay adheres to the [Chrome Web Store User Data Policy](https://developer.chrome.com/docs/webstore/program-policies/policies), including the Limited Use requirements.

## Your control

- Delete any item or clear your history from the popup at any time. A deleted clip can be undone for up to 5 minutes (see above).
- Pause capture in Settings; resume it in Settings or from the popup.
- Turn off adding your clipboard when the popup opens in Settings.
- Export your full history as JSON or CSV at any time. Export is always free.
- In Settings, import a JSON or CSV file you exported earlier. The file is read on your device and nothing is uploaded.
- To have your purchase records (the hash and payment IDs, including those kept after a refund) removed from the license service, write to the address below. After that, the email can no longer be used to activate Pro.
- Uninstalling Clipstay removes all of its stored data from your browser.

## Pro purchase and activation (version 1.1 and later)

Starting with version 1.1, Clipstay has a free plan and an optional Pro plan, a one-time purchase of $4.99. Earlier versions have no Pro plan and none of what follows.

Current purchase options also include the Clipstay + Pagestay Pro bundle for $6.99. Pagestay Pro owners can add Clipstay Pro for $2 through a link inside Pagestay. Clipstay Pro owners can add Pagestay Pro for $2 through a link inside Clipstay starting with version 1.1.3.

- **Payment is accepted by Sold through Link, LLC**, an affiliate of Stripe, as merchant of record, on a Stripe-hosted page that opens in a new browser tab, outside the extension. Link and Stripe collect your name, email address, billing address and card or other payment details to take the payment, calculate and pay taxes, and prevent fraud, under [Link's privacy policy](https://link.com/privacy) and [Stripe's privacy policy](https://stripe.com/privacy). I can see your name, email address, billing address and the payment details Stripe shows a seller (such as amount, country, and card brand and last four digits) in my Stripe account. If checkout asks for, and you give, other order details, such as a phone number, a shipping address or a tax ID, Link may share them with me under its terms. At checkout, Stripe shows an optional question, "How did you hear about this?"; if you answer, I can see your choice with the payment details in my Stripe account and use it only to see which channels bring buyers, and it is not sent to or stored in the extension. I never see or store full card numbers. Clipstay itself never sees any payment information.
- **Activation sends one request** (version 1.1 and later). In Settings you enter the email address you paid with and press Activate. Clipstay then sends **only that email address** to a small license service run by the developer (a Cloudflare Worker), which answers yes or no. If the answer is yes, Pro is switched on locally in your browser. The email address is not saved in the extension.
- **What the license service stores.** The developer's license service (a Cloudflare Worker, shared with Pagestay) stores an unsalted SHA-256 hash of your normalized purchase email (a one-way function, but one that could be matched against a list of known email addresses), per product, together with Stripe payment IDs, so that activation and refunds can work. The email address itself is not stored by the service; it stays with Stripe. Each payment has its own record of the licenses it covers. After a full refund, that payment can no longer be used to activate Pro. If no other unrefunded payment covers the license, its license entry is deleted. The payment record and a refund marker remain without expiry, so a late or repeated notification of the refunded payment cannot switch Pro on again. They contain the Stripe payment ID and, where one was recorded, the email hash; a refund marker for a payment with no known license record can contain only the payment ID. You can have these records removed on request (see “Your control”). A separate replay-prevention marker containing only an opaque HMAC ID and the attempt start time is kept without expiry. No device identifiers or license keys are used.
- **Network checks happen only when you activate Pro or start the $2 upgrade, never in the background.** Your clips, settings and history are never sent for activation or upgrade eligibility. The service sees your IP address like any web server and uses it only to limit repeated requests, as described under Legal basis.
- To use Pro on another computer, enter the same email there.
- Refund terms are on the [Pro refund policy](/clipstay/refunds/) page.

## Who is responsible

Clipstay is made by me, Viktor Ermolov, an individual based in the United States. I am the controller of the personal data described in this policy. Contact: [viktor@ermolov.dev](mailto:viktor@ermolov.dev).

## Legal basis

Your clips and settings stay on your device, and I never receive them. For the data that does leave your device:

- **Activation, the $2 upgrade and Pro licensing** (your purchase email, its hash and payment IDs): to provide the Pro purchase you asked for (performance of a contract, Article 6(1)(b) GDPR and UK GDPR).
- **Refunds, fraud prevention and rate limiting** (payment and refund records, and your IP address, used only to count activation requests in a 60-second window, through Cloudflare's rate limiting, so that repeated requests can be limited; I never write it to my own storage): legitimate interests in handling refunds correctly and protecting the license service from abuse (Article 6(1)(f)).
- **Optional checkout question** (your answer to "How did you hear about this?", if you give one): legitimate interests in seeing which channels bring buyers (Article 6(1)(f) GDPR and UK GDPR). You do not have to answer, the purchase works without an answer, and you can object (see "Your rights").
- **Purchase records:** to meet tax and accounting obligations (Article 6(1)(c)). For Managed Payments purchases, Stripe is the controller of the payment data it processes to complete the purchase and handle support, refunds and disputes, under [Stripe's privacy policy](https://stripe.com/privacy) and [Link's privacy policy](https://link.com/privacy).

## How long data is kept

- Temporary checkout records for the $2 upgrade are kept only as long as needed to complete that checkout, and then deleted automatically.
- Purchase and refund records (the email hash and Stripe payment IDs) are kept for as long as the purchase lets you activate Pro, so that activation and refunds keep working, or until you ask me to delete them (see Your control). After they are deleted, Pro can no longer be activated with that email.
- Stripe keeps payment records under its own retention rules.
- The optional checkout answer stays with the Stripe payment record. I do not copy it into any other system or database, and I use it only for channel counts, which do not identify you.
- Everything stored in your browser stays until you delete it or uninstall Clipstay.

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

Clipstay is not directed to children under 13, or under 16 in the EEA and the UK.

## This website

This policy covers the Clipstay extension. Clipstay has no analytics, has no connection to the ermolov.dev website and sends nothing to it. The website, including this page, uses Cloudflare Web Analytics to measure visits and page performance, and Google Analytics 4 (measurement ID G-CV3FSD2MY4) to measure page views, including campaign parameters in the page address, and clicks on links to the Clipstay and Pagestay Chrome Web Store listings (which link and where on the page). How the website handles visits, including when Google Analytics is not loaded, is described in the [ermolov.dev privacy policy](/privacy/).

## Changes and contact

Last updated: December 2, 2026. Changes to this policy will be posted on this page with a new "last updated" date.

Questions: [viktor@ermolov.dev](mailto:viktor@ermolov.dev).
