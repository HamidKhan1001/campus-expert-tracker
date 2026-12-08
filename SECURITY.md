# Security

## Reporting a problem

If you find a security or privacy problem, please report it privately using GitHub's "Report a vulnerability" button on the Security tab of this repo. If that is not available, open an issue that says you have a security concern, without the details, and the maintainer will arrange a private way to talk.

Please do not post details publicly before it is fixed.

## What counts

- The tracker or the dashboard reading, sending or storing more than the README and PRIVACY.md say.
- A summary file that could contain answers or other private content.
- A way to make the dashboard run a script from a crafted summary file.
- Anything that makes the tool change a training repo.

## Design choices that help

- No server, no accounts and no external requests from the pages.
- The dashboard builds its page with text nodes only, so values from a file are shown as text and never run as code.
- The tracker only reads your repo and writes its own output files.

## Supported versions

Only the latest release is supported. This is a small community project, so replies are on a best-effort basis.
