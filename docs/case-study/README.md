# Shift Desk

[Open the demo](https://vivekp088.github.io/apps/desk/) · [Source revision](https://github.com/Vivekp088/service-desk-operations/tree/0d23b7e11976fde6871452fabf0baa3bc0facbdf) · [Verification file](https://github.com/Vivekp088/service-desk-operations/blob/0d23b7e11976fde6871452fabf0baa3bc0facbdf/web/test.cjs)

## What happens to a departure request when the employee still owns a ticket?

The Flask service handles ticket ownership, assets and role changes through one transactional store. The browser exercise provides a separate practice model.

![Shift Desk application, captured on 28 December 2026](screen.jpg)

## How it works

```mermaid
flowchart LR
  N0["Shift actions"] --> N1["Ownership checks"] --> N2["SQLite transaction"] --> N3["Event log"]
```

## Reproduce the observation

In the browser, take ownership of the printer ticket and move it through the board. Follow the repository verification steps for the U7 departure case.

An open assignment should block departure until the work has been transferred. Check the event log after resolving ownership.

## Scope and limitations

The standalone board and local Flask database do not share a live production queue.

The screenshot records the public demo on 28 December 2026. The linked checks cover the source revision. The hosted demo may change independently.

## Build evidence

- [Regression checks](https://github.com/Vivekp088/service-desk-operations/actions/runs/51628514970) · success
- [Browser model](https://github.com/Vivekp088/service-desk-operations/actions/runs/51628514866) · success
- [CodeQL](https://github.com/Vivekp088/service-desk-operations/actions/runs/51628514896) · success
