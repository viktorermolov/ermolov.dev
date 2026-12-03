---
# Product page for Pagestay. Fields are documented in content/clipstay.md.
# Live in the Chrome Web Store since 1.0.0: the page shows "Add to Chrome" with `storeURL`
# (the ID-only store address, no slug) and `itemID`.
title: "Pagestay — Page Notes for Websites in the Side Panel"
name: "Pagestay"
description: "Pagestay is a Chrome extension for notes in the side panel. Attach a note to a page or a whole site, and everything stays on your device. No account, no sync, no analytics."
headline: "Notes in the side panel, for the page you are on."
tagline: "Notes in the side panel, for pages and sites. Your notes never leave your device."
lede: "Pagestay keeps your notes in Chrome's side panel, next to the page you are reading. Attach a note to a page or to a whole site, and your text is saved as you type. Your notes never leave your device."
date: 2026-10-29
weight: 2
url: "/pagestay/"
type: "project"
schemaType: "SoftwareApplication"
appLanguages: ["en", "ja", "zh-CN"]
status: "live"
# CWS listing has no public ratings yet (facts 03.12.2026). Restore when at least one rating exists.
showReviewLink: false
version: "1.1.0"
whatsNew:
  - "After three days and three visits in which you saved a note, the side panel asks once for a Chrome Web Store rating. Rate Pagestay opens the store reviews; Not now dismisses it. It is not shown the first time you open the panel, and it does not come back."
  - "Japanese and Simplified Chinese follow Chrome's language. English is unchanged."
  - "Get Pro ($4.99) and the bundle ($6.99) open the new checkout pages. Adding Clipstay Pro for $2 is unchanged."
store: "Chrome Web Store"
itemID: "lehddjgolnpdbmmijbefdffhblbgiejj"
storeURL: "https://chromewebstore.google.com/detail/lehddjgolnpdbmmijbefdffhblbgiejj"
privacyURL: "/pagestay/privacy/"
privacyLead: "Your notes stay on your device. Pagestay has no account, no sync, no AI and no analytics. Starting with Pagestay 1.0.1: No network requests, except a one-time check when you activate Pro and an eligibility check when you start the $2 upgrade."
privacyNote: "Pagestay shows no permission warning when you install it; the permissions to follow your tabs and to save backup files are optional and asked for only when you turn those features on."
icon: "/img/pagestay/icon-128.png"
cardImage: "/img/pagestay/notes.webp"
cardImageAlt: "The Pagestay side panel next to a documentation page, listing a note for this page, a note for this site and a global note. Caption: Free, notes for pages and sites."
ogImage: "og/og-pagestay.png"
ogImageAlt: "Pagestay: notes in the side panel, for pages and sites. A Chrome extension for notes."
shortcuts:
  mac: "Control+Shift+N"
  other: "Alt+Shift+N"
highlights:
  - title: "Notes where you read"
    text: "Write in the side panel while you browse, with the page still in view. A note can be global, attached to a whole site, or attached to a single page. Click the toolbar button on a page and its notes are there. Everything is autosaved, and each note keeps its earlier versions."
  - title: "Find and organize them (Pro)"
    text: "Search inside the text of your notes and by tag, and sort notes into folders and tags. The title filter stays free."
    image: "/img/pagestay/search.webp"
    alt: "The Pagestay side panel with the search word Priya, showing one matching note with the matching lines. Caption: Pro, search inside your notes."
  - title: "Rule notes and scheduled backups (Pro)"
    text: "A rule note applies to every page that matches a pattern such as example.com/docs/*. When you open the panel on a matching page, the note is shown for you; Chrome only lets you open the panel yourself, so Pagestay never opens it. Scheduled backups save a copy of your notes to your Downloads folder, keeping the last 7."
    image: "/img/pagestay/organize.webp"
    alt: "The Pagestay side panel editing a rule note for docs.acme.dev, with a folder and a tag. Caption: Pro, folders, tags and rule notes."
  - title: "Yours to keep"
    text: "Deleted notes stay in the trash for 30 days, and you can undo a delete. Export all your notes to JSON or Markdown at any time. Import a Pagestay JSON export with a preview. Export and restore are always free."
features:
  - "Unlimited notes in the side panel, autosaved"
  - "Global, site and page notes"
  - "Version history for every note"
  - "30-day trash with undo"
  - "Export to JSON or Markdown; import Pagestay JSON with a preview and undo, always free"
  - "Title filter"
  - "Keyboard shortcut"
  - "Pro: search inside notes and tags"
  - "Pro: folders and tags"
  - "Pro: rule notes that show a matching note when the panel opens"
  - "Pro: scheduled local backups"
  - "Interface in English, Japanese and Simplified Chinese (follows Chrome's language)"
proPlan: "Pro: $4.99 one-time, no subscription. It adds search inside notes and tags, folders and tags, rule notes and scheduled backups. Pagestay and Clipstay together are $6.99 as a bundle, which unlocks Pro in both. Pagestay Pro owners can add Clipstay Pro for $2 in Options → Plan. You activate Pro by entering your purchase email once. 30-day refund, no questions asked. Prices are in US dollars and include any tax. Pro is sold through Link (Sold through Link, LLC, an affiliate of Stripe), the merchant of record, so your statement shows LINK.COM* ERMOLOV.DEV (your bank or app may shorten it)."
refundsURL: "/pagestay/refunds/"
freePlan: "The free plan has unlimited notes in the side panel, page and site notes, autosave, version history, a 30-day trash, a title filter and export to JSON or Markdown. Your existing notes are never locked, and restoring them is never gated, with or without Pro."
goodToKnow:
  - "Pagestay needs Chrome 130 or newer."
  - "Clicking the toolbar button lets Pagestay read the address of that one tab, for that visit only. To keep the panel following your tabs and to show a dot on the toolbar button when the page or site has a note, press “Enable page notes”. Chrome then asks for the tabs permission, which it words as “read your browsing history”. Pagestay uses addresses on your device only, to find your notes."
  - "Scheduled backups ask for permission to save files only when you turn them on. Turn off “Ask where to save each file” in Chrome's download settings, or backups cannot run unattended."
  - "If Pro is no longer active on a computer (for example, after reinstalling without activating), search inside notes and scheduled backups pause. Existing rules still match pages, and you can open their notes yourself; automatic opening and text previews when the panel opens need Pro. Your notes, folders, tags and rules stay visible and editable. Creating new rules or folders, moving a note into a different folder, or adding tags to a note needs Pro, even when the folder or tag already exists. You can keep or remove existing folder and tag assignments on the free plan."
supportNote: "Include your Chrome version and operating system if you can, and leave out any private text from your notes."
alternativesURL: "/pagestay/alternatives/"
alternativesLabel: "See how it compares"
faq:
  - q: "Where are my notes stored?"
    a: "On your device, in Chrome's local extension storage. Pagestay has no account and no sync. Uninstalling it removes the data, so export your notes first if you want a copy."
  - q: "Does Pagestay read the pages I visit?"
    a: "No. It has no content scripts and no access to page content. It reads only the address of the tab, to find the notes attached to that page or site, and it does not save the addresses of pages you have no note for."
  - q: "Why does Chrome warn about browsing history?"
    a: "Only if you press “Enable page notes”. That asks for the tabs permission, which Chrome words as “read your browsing history”. Pagestay compares the address of the current tab with your notes on your device and sends it nowhere. Without it, Pagestay still works on the tab where you click its button."
  - q: "How do I take my notes with me?"
    a: "Export them to JSON or Markdown in Settings at any time, and import a JSON export on another computer. Export is always free."
  - q: "What happens to my notes if I do not buy Pro, or Pro is no longer active?"
    a: "Nothing is deleted, hidden or locked. Notes in folders and with tags stay visible, editable and exportable on the free plan. Existing rules still match pages, and you can open their notes yourself. Search inside notes, automatic opening and text previews when the panel opens, and scheduled backups need Pro. Creating rules or folders, moving a note into a different folder, or adding tags to a note also needs Pro, including existing folders and tags. You can keep or remove existing folder and tag assignments. Export and restoring a Pagestay JSON export stay free."
  - q: "Can I use Pro on another computer?"
    a: "Yes. Enter the same purchase email in Settings under Plan. Pagestay checks it once, when you press Activate, and does not store the email."
---

Also keep the text you copy? Read [Keep copied text and page notes in Chrome, on this computer](/articles/copied-text-and-page-notes-chrome/) to see how Pagestay and Clipstay work together.
