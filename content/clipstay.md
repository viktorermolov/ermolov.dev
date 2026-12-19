---
# One file per product. The homepage lists every page with `type: project`, sorted by weight.
# status: pending-review | live | archived
#   The site never shows "Pending review". Until the status is `live`, visitors see
#   "Coming soon to the Chrome Web Store" and no store link. When Chrome Web Store
#   publishes the item, change `status` to `live`; `storeURL` is already filled in.
# privacyURL must be <product url>privacy/ (the page must exist). privacyLead and privacyNote are the
# product page's Privacy section text (both required, plain text only). footerPrivacy: false hides the product's privacy link in the footer.
# version: current Chrome Web Store version. whatsNew / whatsNewLead: the What's new block; bullets must match that version's release notes. Leave historical "Starting with …" version scoping in freePlan, goodToKnow and faq unchanged.
title: "Clipstay — Clipboard Manager & History: Pin and Reuse Text Snippets"
name: "Clipstay"
description: "Clipstay is a Chrome extension that keeps your clipboard history on your device: search it, pin it and copy it back in one click. No account, no analytics."
headline: "Your clipboard history, saved."
tagline: "Your clipboard history, saved. Your clips never leave your device."
lede: "Clipstay is a clipboard history manager for Chrome. It saves text you copy on supported web pages to local storage, so you can search it, pin it and copy it back in one click."
date: 2026-10-05
weight: 1
url: "/clipstay/"
type: "project"
schemaType: "SoftwareApplication"
appLanguages: ["en", "ja", "zh-CN"]
status: "live"
version: "1.2.2"
whatsNewLead: "Bug fixes and a new store name. No new permissions, settings or network requests."
whatsNew:
  - "The Chrome Web Store name is now “Clipstay — Clipboard Manager & History: Pin and Reuse Text Snippets”, with a new short description. The Japanese and Simplified Chinese store names and descriptions are updated to match."
  - "In dark theme, the Save and Get Pro buttons in Settings have dark text on light blue, and the small details line under a selected clip is easier to read in both themes (from 1.2.1)."
store: "Chrome Web Store"
itemID: "biellalamlbfmgljmpfppaebblmmhokn"
storeURL: "https://chromewebstore.google.com/detail/biellalamlbfmgljmpfppaebblmmhokn"
privacyURL: "/clipstay/privacy/"
privacyLead: "Your clips stay on your device. Clipstay has no account and no analytics. Starting with Clipstay 1.1.3: No network requests, except a one-time check when you activate Pro and an eligibility check when you start the $2 upgrade."
privacyNote: "Web-page capture skips password fields and Incognito pages. Optional clipboard import in the normal popup can still save text left on your shared system clipboard, including text from Incognito or other apps. You can turn it off in Settings."
icon: "/img/clipstay/icon-128.png"
cardImage: "/img/clipstay/history.webp"
cardImageAlt: "The Clipstay popup showing a list of recent clips, with three pinned. Caption: Your clipboard history, saved."
ogImage: "og/og-clipstay.png"
ogImageAlt: "Clipstay: your clipboard history, saved. A Chrome extension for clipboard history."
shortcuts:
  mac: "Control+Shift+V"
  other: "Alt+Shift+V"
highlights:
  - title: "Copy and cut, saved"
    text: "Copy or cut on supported web pages and Clipstay keeps it, even in tabs you opened before installing. When capture is active and “Add clipboard when the popup opens” is enabled, opening the popup can also save the current clipboard text from other apps."
  - title: "Find it again in seconds"
    text: "Search your history, pin the clips you reuse and copy any of them back with one click. Open Clipstay from the keyboard with the shortcut below, then move through your clips with the arrow keys, copy with Enter, and pin with P."
    image: "/img/clipstay/search.webp"
    alt: "The Clipstay popup filtered by the word git, showing three matching clips. Caption: search by several words in any order, filter by date or pinned clips."
  - title: "You decide what it keeps"
    text: "Exclude sites from web-page capture, pause capture whenever you like, and export your history to JSON or CSV and import it back. Web-page capture skips password fields and Incognito pages. Optional popup clipboard import uses your shared system clipboard and cannot identify where its text came from."
    image: "/img/clipstay/private.webp"
    alt: "The Clipstay Capture settings section with a pause switch, clipboard-import option, resume-baseline explanation and shared-clipboard limitation. Caption: Stays on your device."
  - title: "Free, with an optional Pro"
    text: "Pro removes the history and pin limits. $4.99 (US dollars, including any tax), paid once, no subscription. Unlock it by entering your purchase email once. Search, export and import stay free."
    image: "/img/clipstay/pro.webp"
    alt: "The Plan section of Clipstay settings: free limits, Pro with unlimited history and pins for $4.99 one-time, a Buy Pro button and a field to activate with your purchase email."
features:
  - "Saves copied and cut text on supported web pages"
  - "Works in tabs opened before you installed"
  - "Adds your clipboard when the popup opens (optional)"
  - "Instant search"
  - "Pins for the clips you reuse"
  - "Name your pins (up to 60 characters); names are searchable and included in JSON and CSV exports"
  - "One-click copy back"
  - "Keyboard shortcut"
  - "Excluded sites and a pause switch"
  - "Keyboard control in the popup: search, arrows, Enter to copy, P to pin"
  - "Delete a clip with undo for 5 minutes"
  - "Export to JSON and CSV and import them back, always free"
  - "Interface in English, Japanese and Simplified Chinese (follows Chrome's language)"
proPlan: "Pro: $4.99 one-time, unlimited history and pins. Search, export and import stay free. Clipstay and Pagestay together are $6.99 as a bundle, which unlocks Pro in both. Clipstay Pro owners can add Pagestay Pro for $2 inside Clipstay. 30-day refund, no questions asked. Prices are in US dollars and include any tax. Pro is sold through Link (Sold through Link, LLC, an affiliate of Stripe), the merchant of record, so your statement shows LINK.COM* ERMOLOV.DEV (your bank or app may shorten it)."
refundsURL: "/clipstay/refunds/"
freePlan: "In Clipstay 1.1.4, Free includes 100 unpinned clips and lets you add pins until you have five pinned clips. Existing and imported clips and pins are kept even above those limits. Importing, opening the popup, starting Chrome and Undo do not by themselves trim saved history to 100. When history is full, each genuinely new capture can replace one oldest unpinned clip, and Clipstay lets you know. This includes new clipboard text imported when the popup opens; replacements triggered by an earlier capture can finish later. Pinned clips do not roll off under the history limit. Export and import stay free."
goodToKnow:
  - "Clipstay captures text you copy or cut on supported web pages in Chrome. Chrome-restricted pages, such as the Chrome Web Store and chrome:// pages, do not allow automatic capture."
  - "Text from other apps can still be imported automatically when you open the popup, if capture is active and “Add clipboard when the popup opens” is enabled. Clipstay does not monitor other apps in the background."
  - "The system clipboard is shared with Incognito. Text copied there and left on the clipboard can be saved when you open the normal Clipstay popup. Turn off “Add clipboard when the popup opens” if you do not want that import."
  - "Starting with Clipstay 1.1.4, Resume saves a local fingerprint of the current clipboard before enabling capture. Popup import skips that unchanged text across popup closure and browser restart. It stops skipping it after the popup observes different or empty clipboard content, or Clipstay processes a new permitted page copy or saved-clip copy-back. This concerns the text read at Resume, not everything copied while capture was paused."
  - "Clipstay stores text only."
  - "Each clip stores up to 100 KiB of UTF-8 text. Longer text is truncated to that size. This limit applies to both Free and Pro."
supportNote: "Include your Chrome version and operating system if you can, and leave out any private text you copied."
faq:
  - q: "What does Clipstay save from my clipboard?"
    a: "It saves text you copy or cut on supported Chrome pages, not images or files. Web-page capture skips password fields, Incognito pages and Chrome-restricted pages. If capture is active and you enable “Add clipboard when the popup opens”, Clipstay can also save the current text on the shared system clipboard. It does not monitor other apps in the background."
  - q: "Where is my clipboard history stored?"
    a: "On your device, in Chrome's local extension storage. Uninstalling it removes the data."
  - q: "How do I keep passwords out of my history?"
    a: "Web-page capture skips password fields. The normal popup can still read text left on the shared system clipboard, including text from password managers or Incognito. Turn off “Add clipboard when the popup opens” in Settings if you do not want clipboard import."
  - q: "How do I keep a clip for good?"
    a: "Pin it. Free lets you add a pin while you have fewer than five pinned clips. In Clipstay 1.1.4, existing and imported pins are kept even above five; pinned clips do not roll off under the history limit. You can also export your history at any time."
  - q: "How do I save text from other apps?"
    a: "Leave capture active and “Add clipboard when the popup opens” enabled, copy text in the app, then open Clipstay. The popup can add the current clipboard text. Starting with Clipstay 1.1.4, unchanged text read at Resume is skipped until the popup observes different or empty clipboard content, or a new permitted copy is processed."
  - q: "What does pausing capture do?"
    a: "Starting with Clipstay 1.1.4, pausing capture pauses web-page capture and popup clipboard import. Resume reads the current clipboard and saves a separate local fingerprint before enabling capture; read or storage problems are reported. Popup import skips that unchanged text even after a browser restart. The skip ends when the popup observes different or empty clipboard content, or Clipstay processes a new permitted page copy or saved-clip copy-back. There is no timer that later imports unchanged text. Clipboard reads and capture changes are not atomic; this safeguard does not cover every text ever copied while paused or identify its origin."
  - q: "Why is the same text still skipped after I copy it again in another app?"
    a: "Starting with Clipstay 1.1.4, an identical external-app recopy cannot be distinguished from unchanged clipboard text read at Resume. First let the normal popup observe different or empty clipboard content, then copy the text again. A new permitted page copy, including a recopy of the same text, or copying a saved clip back also ends the skip."
  - q: "How do I take my history with me?"
    a: "Export it to JSON or CSV at any time and import the file on another computer in Settings. Export and import are always free. In Clipstay 1.1.4, importing keeps valid backup clips and pins even above the Free limits; it does not trim saved history to the newest 100. Later genuinely new captures can replace one oldest unpinned clip each when history is full."
  - q: "Can I undo a delete?"
    a: "Yes. After you delete a clip, press Undo or Ctrl/Cmd+Z within 5 minutes, even if you closed the popup. Undo covers the last clip you deleted."
  - q: "Switching from an extension removed in the Manifest V2 cleanup?"
    a: "Clipstay keeps a local text history of what you copy in Chrome."
    link:
      text: "See what it covers and what is different."
      href: "/clipstay/alternatives/"
---

Want saved copied text and notes on the page itself? Read [Keep text you copied in Chrome, and notes for a page, on this computer](/articles/copied-text-and-page-notes-chrome/) to see how Clipstay and Pagestay work together.

