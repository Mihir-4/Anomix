# Anomix V1 Architecture

## Product Scope

Anomix v1 is an admin-only behavioral fraud detection platform built as a portfolio project with a production-leaning architecture.

V1 goals:

- simulate live financial transactions
- score fraud risk in near real time
- hold suspicious transactions automatically
- give admins a live dashboard for monitoring and review
- explain why a transaction was marked risky

V1 constraints:

- no customer-facing UI yet
- no authentication yet
- only synthetic transaction generation, no CSV upload
- admin actions remain dashboard actions only and do not retrain the model in v1

---

## Core Fraud Vision

This project is not limited to PaySim-style fraud only.

The system uses a custom synthetic behavioral schema inspired by financial datasets, including PaySim, but extended to support broader fraud scenarios such as:

- account takeover
- impossible travel / geo anomaly
- velocity fraud
- amount anomaly
- repeated failed payment attempts
- unusual device / new device
- unusual merchant or category shifts

The training and simulation flow will inject fraud scenarios deliberately so the platform can learn and demonstrate realistic behavior patterns.

---

## High-Level Architecture

```text
React Admin Dashboard
        ->
FastAPI Backend
        ->
Fraud Scoring + Decision Engine
        ->
PostgreSQL

Synthetic Transaction Generator
        ->
FastAPI Backend
        ->
Live Dashboard Updates
```

---

## Main Stack

### Frontend

- React
- Vite

### Backend

- FastAPI
- service-oriented monolith in v1

### Database

- PostgreSQL

### ML / Data

- XGBoost as the primary fraud model
- rule-backed baseline and simulator labels during early development
- future support for SHAP-based explanations

---

## Main Entities

### Transaction

Core fields:

- `transaction_id`
- `created_at`
- `user_id`
- `amount`
- `currency`
- `transaction_type`
- `payment_method`
- `merchant_category`
- `channel`
- `status`

Behavioral and context fields:

- `city`
- `country`
- `ip_address`
- `device_id`
- `device_type`
- `failed_attempt_count`
- `time_since_last_txn_seconds`
- `txn_count_1h`
- `txn_count_24h`
- `avg_amount_24h`
- `distance_from_last_location_km`

Balance fields:

- `old_balance_origin`
- `new_balance_origin`
- `old_balance_destination`
- `new_balance_destination`

Model output fields:

- `risk_score`
- `risk_level`
- `decision_status`
- `is_fraud`
- `fraud_reason_tags`
- `model_version`
- `explanation`

### Alert

- `alert_id`
- `transaction_id`
- `severity`
- `status`
- `title`
- `created_at`

### Admin Review

- `review_id`
- `transaction_id`
- `action`
- `reviewed_at`

Supported actions:

- `approve`
- `reject`
- `mark_fraud`

---

## Fraud Categories In V1

### 1. Account Takeover

Signals:

- sudden high-value movement
- new device
- rapid draining behavior
- unusual channel usage

### 2. Impossible Travel / Geo Anomaly

Signals:

- city or country switch in unrealistic time
- very large distance from prior location

### 3. Velocity Fraud

Signals:

- too many transactions in a short window
- repeated transfer or payment bursts

### 4. Amount Anomaly

Signals:

- transaction amount far above recent baseline
- repeated near-threshold behavior

### 5. Repeated Failed Payment Attempts

Signals:

- multiple failures before a success
- rapid retries across methods or channels

### 6. Unusual Device / New Device

Signals:

- first-time device for a user
- uncommon device-channel combination

### 7. Unusual Merchant / Category Shift

Signals:

- high-risk merchant categories
- sudden move away from normal spending categories

---

## Data Generation Strategy

The generator creates many synthetic users with separate histories.

Generator behavior:

- India-based home users by default
- occasional international activity
- normal and fraudulent activity mixed into the stream
- configurable speed and batch size
- start and stop controlled by admin from dashboard

Generated data includes:

- successful transactions
- failed attempts
- fraud labels
- fraud scenario tags

The fraud simulator injects patterns such as:

- impossible travel
- velocity spikes
- amount spikes
- new-device events
- repeated failures

---

## Risk Scoring and Decision Engine

V1 uses a primary scoring path built around `XGBoost`, with a rule-backed baseline available during scaffolding and early data generation.

The decision engine maps risk scores into actions:

- `0.00 - 0.39` -> `approved`
- `0.40 - 0.69` -> `monitored`
- `0.70 - 0.84` -> `held`
- `0.85 - 1.00` -> `held` + high-priority alert

In v1:

- suspicious transactions are automatically held
- held transactions remain blocked until admin action
- admin can approve, reject, or mark fraud

---

## Backend Responsibilities

### Transaction APIs

- list recent transactions
- fetch transaction details
- expose score, status, reasons, and explanation

### Alert APIs

- list open and recent alerts

### Review APIs

- review held transactions
- apply admin action state transitions

### Generator APIs

- start stream
- stop stream
- get runtime state

### Future Realtime Layer

V1 can begin with polling-friendly APIs and a clean service layer.
WebSocket broadcasting can be added on top of the same transaction and alert services without redesigning the domain.

---

## Frontend Responsibilities

The admin dashboard will contain:

- live transaction feed
- active alerts panel
- held transaction queue
- fraud summary cards
- risk distribution and transaction-type analytics
- transaction detail view with explanation
- generator controls for start, stop, and speed

The UI direction is a mix of:

- dashboard monitoring
- decision support system behavior

---

## Persistence Strategy

PostgreSQL stores:

- all generated transactions
- fraud scores and labels
- review decisions
- alert state
- model metadata

All transactions are persisted because historical behavior is needed for:

- user baselines
- analytics
- explanations
- future retraining
- auditability

---

## Suggested Repository Structure

```text
backend/
  app/
    api/
    core/
    db/
    models/
    schemas/
    services/
  ml/
  scripts/

frontend/
  src/
    api/
    components/
    pages/
    styles/

docs/
```

---

## V1 Delivery Sequence

1. scaffold backend, frontend, and database integration
2. build synthetic generator and in-memory scoring baseline
3. add transaction, alert, review, and generator APIs
4. build admin dashboard with live monitoring views
5. replace baseline scoring path with trained `XGBoost`
6. add richer explanation and analytics views

---

## Future Upgrades

- authentication and role-based access
- dedicated generator worker process
- WebSocket streaming
- SHAP explanations
- model version registry
- retraining pipeline
- Kafka or queue-based event processing
- separate customer-facing portal
