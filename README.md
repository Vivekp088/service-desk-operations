# Shift Desk

[Departure with unresolved dependencies · regression guide](CONTRIBUTING.md) · [All 10 demos](https://github.com/Vivekp088/Vivekp088/blob/main/docs/case-studies.md)

[**Illustrated case study**](docs/case-study/README.md) · [Open demo](https://vivekp088.github.io/apps/desk/)

[Launch the shift log](https://vivekp088.github.io/apps/desk/)

## From onboarding to incident ownership

1. Complete a fictional [IT onboarding](https://vivekp088.github.io/apps/onboarding/) ticket. Import its staff CSV here, or use Join to add a team member.
2. In [Latency Watch](https://vivekp088.github.io/apps/monitor/), select Link outage. Advance to minute 2 and export a shift brief.
3. Select the text file under Network brief. Open incidents suggest urgent priority. Other conditions suggest normal. Check the summary, enter a ticket ID and select an active assignee before submitting. Importing the brief alone creates no ticket.
4. Inspect the Queue, resolve the ticket and review its history. Urgent tickets allow one hour and normal tickets eight hours.

The browser keeps local history. Use fictional records, save a JSON workspace before clearing it and keep private information out of notes.

Open `web/index.html` to try the standalone browser tool. Run `node --test web/test.cjs` to exercise its data model.

A local Flask application that connects the ticket queue, device custody, role changes and an event log. All four use the same SQLite transaction so a rejected handoff leaves no partial changes. Designed for one operator using fictional data on localhost. Roles are simulated and do not change directory permissions.

## Run a shift

With Python 3.12 in a virtual environment run `python -m pip install -r requirements.txt`, then `python desk.py`. Open http://127.0.0.1:5051. The working directory holds desk.db. Refresh for current SLA status. Timestamps display in browser time.

| Action | ID | Detail | Expected result |
| --- | --- | --- | --- |
| join | U7 | analyst | Active identity |
| register | LT4 | | Available asset |
| assign | LT4 | U7 | Device in custody |
| urgent | U7 | VPN unavailable | One hour to resolve |
| leave | U7 | | Rejected while ticket is open |
| resolve | 1 | Verified new profile | Resolution retained |
| leave | U7 | | Role removed and device released |

Use the displayed ticket number on an existing database. Move changes a role. Return releases one device. Normal tickets allow eight elapsed hours. Exactly on the deadline counts as met. Late closures stay late. Reassigning a device requires an explicit return.

## Verification

Run `python -m unittest -v`. Tests use temporary databases, including duplicate IDs, boundary times, rejected writes, CSRF handling and escaped display. The event panel counts successful operations and shows the latest 30. It is an application history, not tamper-proof storage. No login, multi-user authorization or business-hours calendar is included. Keep the development server local.

## Review a new starter

Export a closed practice ticket as a handoff from [IT onboarding](https://vivekp088.github.io/apps/onboarding/). Choose that JSON and compare the staff ID, role and request with the approval before confirming. The compact `staff-handoff/1` format requires all six passes. It is unsigned. A staff CSV remains a separate route for IDs and roles only.

Register a device, assign it and expand the staff list. Return every device and resolve outstanding tickets before offboarding. Role changes stay in local browser storage. This lab has no live accounts or directory writes.
