# Anomix Project Status

## Work Done Till Now

### 1. Product Direction and Architecture

- finalized `v1` scope as an admin-only behavioral fraud detection platform
- moved beyond the original PaySim-only idea into a custom synthetic fraud system
- updated the architecture to support:
  - synthetic multi-user transaction generation
  - behavioral fraud scoring
  - admin review workflow
  - model monitoring
  - audit trail
  - real-time dashboard updates

### 2. Backend Foundation

- scaffolded the backend using `FastAPI`
- organized the backend into clear modules for:
  - API routes
  - schemas
  - services
  - database
  - ML
  - generator
- added health check and core config handling
- fixed local environment and CORS handling for frontend/backend communication

### 3. Database and Persistence

- integrated `PostgreSQL`
- added SQLAlchemy models for:
  - transactions
  - alerts
  - admin reviews
- replaced the initial in-memory transaction store with database-backed persistence
- added Alembic migrations
- added alert enrichment migration
- persisted:
  - all transactions
  - alert records
  - admin review actions
  - fraud scores and statuses

### 4. Synthetic Fraud Generator

- built a synthetic transaction generator with multiple fake users
- added separate user histories and balances
- included behavioral/context fields such as:
  - location
  - device
  - payment method
  - merchant category
  - channel
  - failed attempts
  - velocity
  - amount history
- added mixed fraud and normal simulation profiles
- improved realism by introducing:
  - legitimate travel
  - legitimate high-value transactions
  - noisy and borderline cases
  - less clean separation between fraud and non-fraud

### 5. Fraud Scoring and Decision Logic

- implemented rule-based baseline fraud evaluation
- added risk scoring, risk levels, and decision mapping
- supported statuses such as:
  - approved
  - monitored
  - held
  - rejected
  - marked_fraud
- made held transactions reviewable by admin
- kept rule-based simulator labels separate from runtime model inference

### 6. ML Training Pipeline

- created dataset generation pipeline from synthetic transactions
- created model training pipeline using `XGBoost`
- saved trained model artifacts and metadata
- added model registry/loading path
- added user-based evaluation split instead of naive random-only evaluation
- added threshold selection reporting
- stored training metadata such as:
  - model version
  - train/test rows
  - train/test user counts
  - split strategy
  - threshold report
  - key metrics

### 7. Explainability

- added model explanation support to transaction detail
- upgraded explanation from simple signal tags to model-driven contribution text
- separated explanation display into:
  - increased risk contributors
  - reduced risk contributors
  - neutral notes

### 8. API Surface

- built endpoints for:
  - transaction list
  - transaction detail
  - alerts
  - generator state/start/stop
  - review action
  - review history
  - current model metadata
- added WebSocket live dashboard stream for:
  - recent transactions
  - summary counts
  - generator state

### 9. Admin Dashboard Frontend

- scaffolded frontend using `React + Vite`
- built dashboard sections for:
  - summary cards
  - transaction generator controls
  - held transaction review queue
  - transaction detail panel
  - model monitoring
  - review history
  - recent transactions table
- added admin review actions:
  - approve
  - reject
  - mark fraud
- added color-coded decision states
- improved held transaction queue with compact cards and `Show more`
- simplified recent transactions table to more meaningful columns
- improved lower-panel density and overall layout structure

### 10. Realtime Behavior

- moved main dashboard feed from repeated polling to WebSocket streaming
- added WebSocket reconnect logic
- added live connection status in the UI

### 11. UI Cleanup and Iteration

- removed the earlier overly warm “AI dashboard” palette
- replaced it with a cleaner slate/white/blue system
- improved alert readability
- fixed stale transaction detail sync issue
- made generator controls full-width
- tightened spacing and presentation in lower panels

---

## What Is Remaining

### 1. Authentication and Access Control

- add login
- add admin authentication
- add role-based access for future user/admin separation

### 2. Better Production Readiness

- structured logging
- improved health/readiness endpoints
- environment hardening
- error monitoring
- deployment configuration for production

### 3. Model and ML Improvements

- better synthetic labeling realism
- harder fraud scenarios
- richer feature engineering
- model retraining workflow
- model registry/version history in database
- threshold tuning UI or config support
- more rigorous validation and experiment tracking

### 4. Explainability Improvements

- expose structured contribution fields from backend instead of parsing strings in frontend
- richer feature-level explanation formatting
- possible SHAP integration in future

### 5. Realtime and Architecture Upgrades

- optional separate generator worker service
- optional queue/event architecture
- optional Kafka/event streaming in later phase
- WebSocket connection status/error indicators can still be refined further

### 6. Dashboard and UX Improvements

- more polished responsive behavior across screen sizes
- cleaner sidebar or collapsible navigation
- better visual hierarchy in model and review sections
- analytics charts for fraud trends, type distribution, and risk bands

### 7. Review and Audit Features

- richer audit filters
- review notes from admin
- search/sort/filter in review history
- transaction status filtering

### 8. Data Management

- seeded demo reset tools
- dataset export tooling
- archival strategy for large transaction history

### 9. Testing

- backend unit tests
- API integration tests
- frontend component and interaction tests
- end-to-end tests for generator/review workflow

### 10. Documentation and Delivery

- stronger GitHub-ready `README`
- screenshots/gifs for portfolio presentation
- deployment instructions
- v2 roadmap document

---

## Current Project Position

Anomix can now be considered:

- `v1 complete` as a full-stack working fraud detection prototype
- strong enough for portfolio/demo use
- production-leaning in architecture
- not yet fully production-ready in security, reliability, and ML maturity
