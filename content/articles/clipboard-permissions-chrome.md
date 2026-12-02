---
aliases:
  - /notes/clipboard-permissions-chrome/
title: "What a clipboard extension can see: Chrome clipboard permissions explained"
description: "What Chrome’s install warnings mean for a clipboard extension, which permissions let it read copied text or a web page, and what it still cannot see."
date: 2026-11-29
publishDate: 2026-11-29
weight: 8
product: clipstay
---

Adding a clipboard extension from the Chrome Web Store is not only a button. Before the extension is installed, Chrome can show permission warnings. Those warnings describe what the extension is allowed to do, not a promise of how one product is written.

The same word, “clipboard,” covers more than one kind of access. One permission lets an extension read data you copy and paste. A separate kind of access lets it run on the web pages you visit, which is enough to read more than the text you just copied. The built-in lists already on Windows, Mac and ChromeOS are a different tool; the steps for those are in [How to see your clipboard history in Chrome (Mac, Windows, ChromeOS)](/articles/clipboard-history-chrome/).

## The warnings at install

Chrome publishes the warning text for many permissions in its [permissions list](https://developer.chrome.com/docs/extensions/reference/permissions-list).

- `clipboardRead` lets the extension paste items from the clipboard using the web platform Clipboard API. The warning is **Read data you copy and paste.**
- `clipboardWrite` lets the extension cut and copy items to the clipboard using that same API. The warning is **Modify data you copy and paste.**

Host permissions, and content scripts declared for a set of sites, are a different category. Chrome [shows a warning](https://developer.chrome.com/docs/extensions/develop/concepts/declare-permissions) when an extension asks for them, or later adds or changes those match patterns. For access that covers every website, expect Chrome to warn that the extension can read and change your data on all websites. The exact wording can differ between Chrome versions.

Some permissions do not show an install warning. In the same list, `storage`, `unlimitedStorage`, `scripting` and `activeTab` have no warning text.

## What the clipboard permissions allow

`clipboardRead` is not limited to text you copy on a web page. It lets the extension read what is on the clipboard through the Clipboard API, including text left there by another app, when the extension actually performs that read. It does not, by itself, mean the extension is watching other applications in the background.

`clipboardWrite` lets the extension put text back on the clipboard, which is how a saved item can be copied in one click.

A Manifest V3 service worker cannot read the clipboard. Starting in Chrome 157, a service worker that has `clipboardWrite` can write to the clipboard directly; earlier versions needed an offscreen document. Chrome documents this in the [service worker migration guide](https://developer.chrome.com/docs/extensions/develop/migrate/to-service-workers).

## What host access and content scripts allow

A [content script](https://developer.chrome.com/docs/extensions/develop/concepts/content-scripts) runs in the context of a web page. Chrome’s documentation says it can read details of the pages the browser visits, make changes to them, and pass information to the extension. Host permissions for `http://*/*` and `https://*/*`, or a content script that matches `<all_urls>`, give that kind of reach on ordinary websites.

That is more power than “see the sentence I just copied.” An extension with those permissions could read other text on the page, not only the current selection. Whether a given product does that is a matter of how it is written, and of what its privacy policy states. The install warning is about the permission, not the product’s code.

The narrower alternative is [`activeTab`](https://developer.chrome.com/docs/extensions/develop/concepts/activeTab). It grants temporary access to the tab you are on when you click the extension’s icon, use its keyboard shortcut, or run another listed user gesture. Chrome shows no install warning for it. Access lasts while you stay on that page and is revoked when you navigate away or close the tab. It is not granted on restricted pages such as `chrome://` pages. `activeTab` is not enough if the extension needs to notice a copy or cut on a page without that click or shortcut.

## What an extension still cannot see

Permissions have limits, even broad ones.

Users must turn on access to `file://` URLs, and access in Incognito, on the extension’s details page. Chrome documents both switches under [Declare permissions](https://developer.chrome.com/docs/extensions/develop/concepts/declare-permissions). Until that Incognito switch is on, the extension does not run in Incognito windows.

Restricted pages, including `chrome://` pages and the Chrome Web Store, do not allow an extension to inject itself the way an ordinary website does. Automatic capture of a copy on those pages is not available.

The system clipboard is shared across apps and with Incognito. Reading it can therefore include text that was not copied on a normal web page. That is a property of the shared clipboard, not a background watch of other apps.

## What Clipstay 1.1.6 asks for

[Clipstay](/clipstay/?utm_source=ermolov.dev&utm_medium=referral&utm_campaign=clipboard-permissions-chrome&utm_content=intro-clipstay) is a Chrome extension that saves text you copy or cut on supported web pages, on this computer. [Add Clipstay from the Chrome Web Store](https://chromewebstore.google.com/detail/biellalamlbfmgljmpfppaebblmmhokn?utm_source=ermolov.dev&utm_medium=referral&utm_campaign=clipboard-permissions-chrome&utm_content=cta-clipstay-top).

The published 1.1.6 manifest (tag `v1.1.6`) requests `storage`, `unlimitedStorage`, `clipboardRead`, `clipboardWrite` and `scripting`. It also requests host permissions for `http://*/*` and `https://*/*`, and it declares a content script on `<all_urls>`, in all frames, at `document_start`. Chrome’s install warnings for that combination are the clipboard warnings above, plus the host-access warning. `storage`, `unlimitedStorage` and `scripting` do not add a warning in the permissions list.

Those host and content-script permissions would allow reading more of a page than the copied text. Clipstay’s 1.1.6 content script is written to run when you copy or cut: it reads the selected text, or the text the page itself placed on the clipboard for that event, and it skips password fields. It does not capture in Incognito, even if the extension is allowed there. The page’s host is used to honor excluded sites; a saved clip keeps the text and the time it was copied, not the address of the page. That matches the [Clipstay privacy policy](/clipstay/privacy/).

`clipboardRead` is used when you open the popup, if “Add clipboard when the popup opens” is on and capture is not paused, so text already on the system clipboard can be saved, including text from other apps. Because the system clipboard does not record where text came from, something you copied in an Incognito window or from a password manager can be saved this way too. Starting with Clipstay 1.1.4, Resume (turning capture back on after a pause) also reads the current clipboard to set a local fingerprint, even when that import option is off. Clipstay does not watch other apps in the background. `clipboardWrite` is used to put a saved item back on the clipboard when you click it. `scripting` is used to start capture in tabs that were already open when the extension was installed or updated. The [privacy policy](/clipstay/privacy/) lists these permissions and what each one is used for.

You can exclude sites, or pause capture, in Settings. Turn off “Add clipboard when the popup opens” if you do not want the popup to import the current clipboard.

The [Clipstay page](/clipstay/?utm_source=ermolov.dev&utm_medium=referral&utm_campaign=clipboard-permissions-chrome&utm_content=cta-clipstay) has the product details. The [privacy policy](/clipstay/privacy/) lists what is stored and why each permission is requested. [Add Clipstay from the Chrome Web Store](https://chromewebstore.google.com/detail/biellalamlbfmgljmpfppaebblmmhokn?utm_source=ermolov.dev&utm_medium=referral&utm_campaign=clipboard-permissions-chrome&utm_content=cta-clipstay-bottom).
