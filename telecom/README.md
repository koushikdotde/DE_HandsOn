# Telecom Customer Experience & Revenue Assurance Platform

A personal practice project using **synthetic data only**.

## Business background

A telecom company holds call records, complaints, billing, customer, plan and tower data in separate files. Teams cannot easily see where the network is failing, where revenue is being lost, which numbers look fraudulent or which customers may leave.

## Objective

Bring the data together into one trusted platform that refreshes daily.

## Users and requirements

| Team | Question to answer | Requirement |
|---|---|---|
| Network | Which towers are performing badly? | Calls and drop rate per tower in 5-minute windows; flag towers with a daily drop rate above 5% |
| Fraud | Which numbers look suspicious? | Flag more than 100 calls in an hour (possible SIM box) and any usage on an inactive SIM |
| Revenue assurance | Are we billing what customers used? | Compare call records with billing; flag gaps above 2% |
| Retention | Who may leave? | Flag customers with repeated dropped calls, complaints or falling usage |

## Data sources

| Source | Format |
|---|---|
| Call detail records | CSV, daily |
| Complaints | JSON (standing in for an API) |
| Billing | CSV |
| Customers | CSV |
| Tariff plans | Excel |
| Tower inventory | XML |

## Data rules

1. Remove duplicate call records.
2. Quarantine records with a missing number or negative duration, with a reason code.
3. Include late-arriving records without double counting.
4. Keep history of customer and tower changes.
5. Mask or hash phone numbers in reporting tables.
6. Rerunning a day must give the same result.

## Deliverables

- Clean and reconciled tables
- Network, fraud, revenue and retention outputs
- A dashboard for each team

## Out of scope

Real customer data, SMS and mobile data usage, and continuous real-time processing.

## Technical design

To be added.
