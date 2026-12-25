# legal

This repository contains baseline legal notices and privacy policies for websites,
apps, and software distributed under the name **Cismypa**.

Last reviewed: 2026-05-22

## Documents

- [impressum.md](impressum.md) - German legal notice
- [legal-notice-en.md](legal-notice-en.md) - English legal notice
- [datenschutz.md](datenschutz.md) - German privacy policy
- [privacy-en.md](privacy-en.md) - English privacy policy

The German documents are the source and controlling publication texts for
German/EU use. The English documents are non-binding convenience translations
and should be kept in sync with the German source texts.

## Generate HTML for Google Sites

Run [generate-html.py](generate-html.py) from the repository root to generate
Google Sites-ready HTML snippets from the four publication Markdown files:

```bash
# macOS/Linux
./generate-html.py

# macOS/Linux alternative
python3 generate-html.py

# Windows
py generate-html.py
```

The script writes these generated files next to the Markdown sources:

- `datenschutz.html`
- `impressum.html`
- `legal-notice-en.html`
- `privacy-en.html`

These HTML files are ignored by Git. Regenerate them whenever a Markdown source
changes, then paste the relevant HTML file contents into Google Sites via
`Insert > Embed > Embed code`.

To publish, run:

```bash
./generate-html.py --paste
```

It regenerates the HTML, then for each page whose HTML changed since the last
publish it copies the file to the clipboard and waits. In the Google Sites
editor, click the page's embed, then Edit, select all, paste, then Next and
Insert. Press Enter in the terminal for the next page. Finally click **Publish**
in Google Sites. Published hashes are stored in `.published.json` (ignored by
Git). Use `--paste --all` to go through all four pages.

If `pandoc` is installed, the script uses it for Markdown conversion. If not, it
falls back to a small built-in converter that supports the Markdown subset used
by these legal documents. Internal links between the Markdown files are rewritten
to the corresponding published Google Sites URLs (`PAGE_URLS` in the script).

## Current legal baseline

The documents are aligned to the following German and EU framework as of the
review date:

- provider identification under [§ 5 DDG](https://www.gesetze-im-internet.de/ddg/__5.html)
- media-law responsible person under [§ 18 MStV](https://www.gesetze-bayern.de/Content/Document/MStV-18), where applicable
- terminal-device access and cookies under [§ 25 TDDDG](https://www.gesetze-im-internet.de/ttdsg/__25.html)
- GDPR transparency and data-subject rights under Regulation (EU) 2016/679
- Digital Services Act contact-point and intermediary-liability rules under
  [Regulation (EU) 2022/2065](https://eur-lex.europa.eu/eli/reg/2022/2065/oj),
  where an offer is an intermediary service
- consumer dispute information under [§ 36 VSBG](https://www.gesetze-im-internet.de/vsbg/__36.html), where applicable
- accessibility information under the
  [BFSG](https://www.gesetze-im-internet.de/bfsg/) and
  [BFSGV](https://www.gesetze-im-internet.de/bfsgv/), where a product or
  service falls into their scope

The former references to the TMG and MDStV are obsolete and should not be used
for newly published notices.

## Operational assumptions

These documents assume a conservative default setup:

- sole proprietorship operated by Development Dr. rer. nat. Markus Borris
- no non-essential tracking, analytics, advertising cookies, or profiling
- no direct newsletter, payment, customer account, forum, or cloud-sync feature
- no user-generated content, hosting platform, online marketplace, or other
  intermediary-service workflow unless a service-specific notice says otherwise
- apps operate offline unless a service-specific notice says otherwise
- app-store providers process their own store, purchase, crash-report, and rating data
- no direct sale or disclosure of personal data

If an individual website, app, or software product uses additional processing,
add a specific section before publishing the policy. Typical examples are
hosting providers with CDN logs, support forms, account systems, payments,
newsletter tools, analytics such as Google Analytics, advertising networks,
push notifications, crash-reporting SDKs, maps, embedded videos, social media
plugins, or cloud backup/synchronization.

Before publication, also confirm whether the specific service needs:

- a VAT identification number, business identification number,
  regulated-profession information, or supervisory authority in the legal notice;
- mandatory consumer dispute resolution participation details;
- Digital Services Act terms, notice-and-action, moderation, transparency, or
  contact-point details beyond the baseline contact address;
- BFSG/BFSGV accessibility information for covered products or services,
  especially consumer-facing e-commerce, e-books and related software,
  telecommunications, banking, or passenger-transport services.

The former EU Online Dispute Resolution platform has been
[discontinued since 20 July 2025](https://consumer-redress.ec.europa.eu/site-relocation_en?event=main.help.show).

This repository is not a substitute for legal advice. Have the final, deployed
version reviewed against the actual service implementation.
