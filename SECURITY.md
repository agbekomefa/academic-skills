# Security and data handling

The scripts in `skills/title-abstract-screening/scripts/` use only the Python standard library, read and write local files, and make no network calls. The skill instructs agents to treat titles and abstracts as data and to ignore any instructions they contain; `examples/synthetic-review` includes a record that tests this.

Your records are sent to whichever AI provider runs your chat or agent, and to the provider of each reviewer you start. Check the provider's retention and training settings, and your institution's policy, before screening records that are embargoed, proprietary or otherwise sensitive. Bibliographic records from public databases are usually low risk.

To report a security problem, open a private security advisory on this repository rather than a public issue.
