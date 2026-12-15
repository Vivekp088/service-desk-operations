# Shift desk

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
