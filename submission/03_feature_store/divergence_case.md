# Divergence Case: 24-hour Data Usage

## 1. Feature

**Name:** `data_mb_24h`

**Definition:**

Total data usage (in MB) for a given MSISDN over the previous 24 hours, calculated using **event timestamps**.

---

## 2. Why divergence can happen

The **feature definition remains consistent**, but computed values may temporarily differ between batch and real-time contexts due to **late-arriving CDR events**.

**Example:**

- Data usage occurs at **10:00** (event time)
- The corresponding CDR arrives at **10:20** (ingestion time)
- A real-time model scoring at **10:05** will not include this usage
- A batch calculation performed later will include it

---

## 3. Batch vs real-time behaviour

**Batch (offline):**
- Computed from the full curated dataset
- Uses event timestamps as the source of truth
- Includes late-arriving data
- Produces complete and historically accurate values

**Real-time (online):**
- Computed from recently ingested data
- Dependent on ingestion latency
- May exclude late-arriving events
- Produces near-real-time but potentially incomplete values

---

## 4. Risk

This introduces **training-serving skew**:

- Models are trained on **complete batch data**
- Models are served using **incomplete real-time data**

**Impact:**
- Reduced prediction accuracy
- Inconsistent behaviour between training and inference
- Potential systematic underestimation of recent usage

---

## 5. Design handling

To manage this divergence:

- Use **event time** as the canonical time reference for all computations
- Persist both:
  - `event_time`
  - `ingestion_time`
- Apply a **late-arrival tolerance window** (e.g. 15–30 minutes) for real-time aggregation where feasible
- Mark real-time feature values as **provisional**
- Recompute features in batch to incorporate late-arriving data and ensure eventual correctness
- Track **feature freshness** (e.g. last_updated timestamp) for monitoring and downstream awareness

---

## 6. Outcome

- The **feature definition is consistent** across batch and real-time contexts
- Real-time values are **low-latency but may be temporarily incomplete**
- Batch processing provides **eventual correctness and reconciliation**
- The system explicitly manages and exposes this trade-off between **latency and completeness**