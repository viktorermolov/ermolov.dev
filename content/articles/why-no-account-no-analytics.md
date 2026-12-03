---
aliases:
  - /notes/why-no-account-no-analytics/
title: "Why Clipstay and Pagestay have no account and no analytics"
description: "Clipstay and Pagestay keep your clips and notes on this computer. They have no account and no analytics. Pro is unlocked by entering a purchase email once."
date: 2026-12-09
publishDate: 2026-12-09
weight: 9
product:
  - clipstay
  - pagestay
---

[Clipstay](/clipstay/) saves text you copy in Chrome. [Pagestay](/pagestay/) keeps notes in the side panel, attached to a page or a site. Neither extension asks you to create an account, and neither includes analytics. Your clips and notes stay on this computer.

Because the data is stored on the device, there is no Clipstay or Pagestay account to sign in to, and the extensions do not send any measurement of how you use them. The one exception is optional Pro, which is unlocked by entering a purchase email once.

## What “no account” means

There is no account to register, and no sign-in inside the extension. Clipstay’s clips and settings stay on your device. Pagestay has no account and no sync: your notes, the addresses they are attached to, and your settings stay on your device as well.

Both keep that data in Chrome’s local extension storage (`chrome.storage.local`) on the computer. Signing in to Chrome does not copy it to another computer. Uninstalling the extension removes what it stored in the browser. If you want the same clips or notes on another computer, export a file and import it there. Export is always free.

Pagestay does not save your browsing history, the pages you visit without writing a note, or the content of web pages. It has no content scripts and no access to page content. Clipstay never sends your clips anywhere, and it does not save the address of the page you copied from.

[Where your browser notes actually live, and how to back them up](/articles/browser-notes-backup/) is the note on storage, export and backup for Pagestay. [What a clipboard extension can see: Chrome clipboard permissions explained](/articles/clipboard-permissions-chrome/) explains the permissions Clipstay requests.

## What “no analytics” means

The extensions have no analytics. They have no connection to the ermolov.dev website and send nothing to it.

That claim is about the extensions, not about this website. The website, including the product and privacy pages, uses Cloudflare Web Analytics to measure visits and page performance, and — for visitors outside the European Economic Area, the United Kingdom, Switzerland, Gibraltar and the Crown Dependencies, and not when the browser sends a Global Privacy Control signal — Google Analytics 4 to measure page views and clicks on links to the Clipstay and Pagestay Chrome Web Store listings. The [ermolov.dev privacy policy](/privacy/) describes that measurement. Opening this page is not the same as the extension sending data.

If you only use the free version of either extension, the product privacy policies state that no personal information is collected.

## The exception: activating Pro

Each extension has a free plan and an optional Pro plan, a one-time purchase. You unlock Pro by entering the email you paid with, once, in Settings (Clipstay) or in Options under Plan (Pagestay).

Starting with Clipstay 1.1.3 and Pagestay 1.0.1, the extensions make no network requests except a one-time check when you activate Pro and an eligibility check when you start the $2 upgrade (the path for owners of one Pro plan who add the other). Those checks never run in the background. Your clips, notes, settings and history are not sent for activation or upgrade eligibility. The $2 eligibility check sends your email, the target product and an attempt ID to the license service, which starts a Stripe checkout and keeps a temporary record of that attempt.

Activation works like this. You enter the purchase email and press Activate. The extension sends only that email address — Pagestay also sends the product name “pagestay” — to a small license service run by the developer (a Cloudflare Worker). The service answers yes or no. If the answer is yes, Pro is switched on locally in your browser. The email address is not saved in the extension. The license service stores a hash of that email, together with Stripe payment IDs, so that activation and refunds can work. The email address itself stays with Stripe. To use Pro on another computer, enter the same email there.

Payment is accepted by Sold through Link, LLC, an affiliate of Stripe, as merchant of record, on a Stripe-hosted page that opens in a new browser tab, outside the extension. The extension itself never sees any payment information. For Managed Payments purchases, the privacy policies state that Stripe is the controller of the payment data it processes to complete the purchase and handle support, refunds and disputes.

Stripe's checkout page shows an optional dropdown question, “How did you hear about this?”. If you answer, the developer can see your choice with the payment details in the Stripe account and uses it only to see which channels bring buyers. The answer stays with the Stripe payment record, and it is not sent to or stored in the extension.

Buying Pro is optional. The free plans keep working without it, including export.

## Privacy policies and the store listings

The full account of what each extension stores, and of the license service, is in the [Clipstay privacy policy](/clipstay/privacy/) and the [Pagestay privacy policy](/pagestay/privacy/). The Chrome Web Store listings state the same limits: no account, no analytics, and no network requests except those Pro checks.

The [Clipstay page](/clipstay/) and the [Pagestay page](/pagestay/) have the product details. [Add Clipstay from the Chrome Web Store](https://chromewebstore.google.com/detail/biellalamlbfmgljmpfppaebblmmhokn?utm_source=ermolov.dev&utm_medium=referral&utm_campaign=why-no-account-no-analytics&utm_content=article-bottom). [Add Pagestay from the Chrome Web Store](https://chromewebstore.google.com/detail/lehddjgolnpdbmmijbefdffhblbgiejj?utm_source=ermolov.dev&utm_medium=referral&utm_campaign=why-no-account-no-analytics&utm_content=article-bottom).
