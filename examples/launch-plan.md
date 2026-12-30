# Launch plan for the booking app

This is an example of the kind of file an AI usually returns: long, with lists, tables and code. The launch happens in three waves over six weeks, starting with a small group of customers.

## Summary

The app lets salons and clinics take bookings without back-and-forth messages. The first version covers the calendar, reminders and cancellation. Payments come later.

- **First audience:** salons with 2 to 8 professionals
- **Promise:** book a slot in under a minute
- **Goal:** 40 active salons by the end of week six

> [!IMPORTANT]
> The second wave only starts when reminders are arriving in at least 95% of cases.

## How booking works

The customer picks a service, sees the free slots and confirms. The salon gets notified right away.

```mermaid
flowchart LR
  A[Picks a service] --> B[Sees free slots]
  B --> C{Slot still free?}
  C -- Yes --> D[Confirms]
  C -- No --> B
  D --> E[Reminder 24h before]
```

### Calendar rules

1. Each professional has their own schedule
2. A slot is held for 5 minutes while the customer confirms
3. Cancellation is free up to 3 hours before

### Example call

```javascript
const response = await fetch("/api/bookings", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    service: "haircut",
    professional: 12,
    start: "2027-02-08T14:30"
  })
});
```

## Schedule

| Wave | Weeks | Salons | Goal |
|---|---|---|---|
| Pilot | 1 and 2 | 5 | Find calendar bugs |
| Opening | 3 and 4 | 15 | Validate reminders |
| Expansion | 5 and 6 | 40 | Measure retention |

## What is left to do

### Product

- [x] Slot picker screen
- [x] Professional sign-up
- [ ] Automatic reminder
- [ ] Cancellation by the customer

### Promotion

- [ ] Landing page
- [ ] Short video showing a booking
- [ ] List of the first 5 salons

## Risks

### Reminders do not arrive

If delivery fails, the customer forgets and the salon loses the slot.

- Watch the delivery rate every day
- Have a second channel ready

### Salon keeps using the paper notebook

Two calendars at the same time cause double bookings.

- Import the current calendar on day one
- Follow the first week closely

## Next steps

1. Close the pilot list
2. Test reminders with the team
3. Set the date of the first wave
