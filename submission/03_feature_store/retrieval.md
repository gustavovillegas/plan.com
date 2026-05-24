# Feature Retrieval

## 1. Offline retrieval for training

Training jobs must retrieve features using **point-in-time correct logic** to avoid data leakage.

This means:

- Only feature values available at the time of prediction can be used
- Both `event_time` and `ingestion_time` must be considered

**Example:**

prediction_timestamp = 2026-05-15 10:00:00

Include feature rows where:

event_time <= prediction_timestamp  
AND ingestion_time <= prediction_timestamp

This ensures that training data reflects what would have been known at prediction time.

---

## 2. Online retrieval for inference

Online inference retrieves the latest available feature values at low latency.

**Typical access patterns:**

- `customer_id` → customer-level models (e.g. churn, billing)
- `msisdn` → real-time models (e.g. fraud, anomaly detection)

**Characteristics:**

- Optimised for fast lookup
- May return incomplete data due to ingestion latency
- Uses most recent available values, not point-in-time reconstruction

---

## 3. Freshness and SLA

Different features have different freshness requirements:

- Monthly billing features → available after billing cycle closes
- Recent usage features → refreshed near real-time (minutes)
- Reference features → refreshed on change

**Key considerations:**

- Track `feature_updated_at`
- Define acceptable staleness thresholds
- Monitor SLA breaches

---

## 4. Handling late-arriving data

Late CDR events can impact feature correctness.

**Design approach:**

- Offline store supports recomputation of affected periods
- Features include both `event_time` and `ingestion_time`
- Online features may be marked as provisional
- Late events are incorporated in subsequent updates

---

## 5. Summary

- Offline retrieval prioritises correctness (no data leakage)
- Online retrieval prioritises latency (fast access)
- Both must share consistent feature definitions to avoid training-serving skew