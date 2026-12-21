# Data residency is not operational sovereignty—map every control dependency

Distinguished Engineer · Day88 · 15 minutes

Turn a vague sovereignty requirement into an explicit control-dependency map covering data, metadata, identity, keys, operators, support, and disconnected continuity.

## Recall (2 minutes)

<p><a href="../Day45/distinguished-engineer.html">Day45: During an incident, one person commands while another changes the system</a></p><p>Who should apply operational changes in the described incident?</p><details><summary>Recall first, then reveal the refresher</summary><p>The Ops group coordinated with the Incident Commander. A single operating lane reduces conflicting changes while command retains the high-level state.</p></details><p><a href="../Day48/distinguished-engineer.html">Day48: Measure decision wait separately from engineering work</a></p><p>Why measure decision wait separately?</p><details><summary>Recall first, then reveal the refresher</summary><p>It identifies a governance queue that more implementers may not change. Separate components make the actual delay visible.</p></details>

## Understand (4 minutes)

Keeping a passport in a safe inside your house answers one question: where is the passport? It does not answer who knows the combination, who holds the spare key, where the alarm is monitored, or whether a remote operator can unlock the door. Cloud data residency has the same boundary.

Data residency says where specified data is stored or processed. Operational sovereignty asks a wider question: which jurisdiction and people control the metadata, identities, encryption keys, administrative operations, support path, and ability to keep running when an external connection is unavailable? A workload can satisfy one requirement without satisfying the other.

A Distinguished Engineer should begin with the actual policy or risk statement, not a vendor label. Build a control matrix. Name every protected data class, including configuration and logs. Trace identity and control-plane calls. Record who can authorize key use, which people can administer or support the service, which customer actions can export data, and which external dependencies are needed during isolation. Then match evidence to each control.

Foundation. Residency, access control, key custody, operational control, and resilience are separate properties. New developments. AWS made its European Sovereign Cloud generally available on January 14, 2026 with a separate partition, dedicated IAM and billing, EU metadata controls, EU operations, and independent infrastructure. Microsoft updated its documented EU Data Boundary transfers on December 9, 2026, explicitly describing continuing operational, security, support, directory, network, and customer-initiated transfer cases. Google updated Sovereign Controls by Partners documentation on December 10, 2026, covering partner-operated boundaries and key management. Architecture claim. Product capabilities are evidence inputs, not a compliance conclusion. The customer architecture, connected services, configuration, contracts, and legal interpretation still determine whether a requirement is met.



A synthetic payment-event platform has six control dependencies: customer data, metadata/configuration, identity/control plane, encryption-key custody, operations/support, and disconnected continuity.

Putting only event data in the required region brings 1 of 6 authored controls inside the boundary. Adding external key custody brings the toy map to 2 of 6. Keeping metadata and approved operators/support inside brings it to 4 of 6, but a global identity system and a recovery path that needs external connectivity still cross the line.

The final view brings all six dependencies into the approved operating boundary: data and metadata stay inside; identity and control-plane authority are local to the boundary; keys are controlled by the approved custodian; operations and support meet the personnel rule; and the service can continue through the stated disconnected scenario. This does not certify a real cloud. It shows why “deployed in region” is only the first row of the decision.



## Read the visual

The visual uses the same six-row denominator in every view. Each control card sits either left of the dashed approved boundary or right in the outside/unverified area. Moving from region-only to independent operation visibly moves data, metadata, identity, keys, operators, and continuity one property at a time; it does not pretend that placing the payload moves the other five controls automatically.

## Use case: when to use this

Part of the 4-minute explanation.

**When it fits.** Use this control map when regulated financial, public-sector, healthcare, or critical-infrastructure workloads require more than ordinary regional placement—for example, when procurement says data must remain in-jurisdiction and operations must remain locally controlled.

**Practical example.** For a Kafka and Spark payment platform, trace event payloads, topic and bucket names, IAM identities, KMS or external-key calls, CI/CD credentials, telemetry, support cases, backups, DNS, certificate authorities, and the recovery path. One global IdP or monitoring export can cross a boundary even when every S3 object remains regional.

**How to decide.** Translate the governing requirement into testable controls with legal, security, privacy, resilience, and product owners. Select the least complex deployment that satisfies those controls. A normal region may be sufficient for residency; stronger key, personnel, partition, partner, or disconnected-operation controls belong only where the requirement and threat model justify their cost and service constraints.


## Step through the code (within the 5-minute exploration)

Spend about two minutes here and three in the interactive lab. These are actual recorded executions of the synthetic example, replayed in the HTML page.

```python
controls=['customer data','metadata/config','identity/control plane','key custody','operations/support','disconnected continuity']; evaluate=lambda name,inside:{'name':name,'inside':inside,'outside':[c for c in controls if c not in inside],'inside_count':len(inside),'outside_count':len(controls)-len(inside),'control_coverage_pct':round(len(inside)/len(controls)*100)}; region_only=evaluate('region only',['customer data'])
key_custody=evaluate('region plus external keys',['customer data','key custody'])
bounded_ops=evaluate('bounded data and operations',['customer data','metadata/config','key custody','operations/support'])
independent=evaluate('independent operating boundary',controls); decision={'region_only':region_only,'key_custody':key_custody,'bounded_ops':bounded_ops,'independent':independent,'rule':'map control dependencies to the stated sovereignty requirement'}
```

1. Regional placement covers customer data, while five authored control dependencies remain outside or unverified.

   Changed values: `{"controls": ["customer data", "metadata/config", "identity/control plane", "key custody", "operations/support", "disconnected continuity"], "region_only": {"name": "region only", "inside": ["customer data"], "outside": ["metadata/config", "identity/control plane", "key custody", "operations/support", "disconnected continuity"], "inside_count": 1, "outside_count": 5, "control_coverage_pct": 17}}`

2. Approved key custody improves control coverage to two of six; it does not move metadata, identity, operators, or continuity.

   Changed values: `{"key_custody": {"name": "region plus external keys", "inside": ["customer data", "key custody"], "outside": ["metadata/config", "identity/control plane", "operations/support", "disconnected continuity"], "inside_count": 2, "outside_count": 4, "control_coverage_pct": 33}}`

3. Metadata and approved operators bring four controls inside, leaving identity authority and disconnected continuity unresolved.

   Changed values: `{"bounded_ops": {"name": "bounded data and operations", "inside": ["customer data", "metadata/config", "key custody", "operations/support"], "outside": ["identity/control plane", "disconnected continuity"], "inside_count": 4, "outside_count": 2, "control_coverage_pct": 67}}`

4. The final authored state closes all six rows, but it remains a toy requirement map rather than a compliance verdict.

   Changed values: `{"independent": {"name": "independent operating boundary", "inside": ["customer data", "metadata/config", "identity/control plane", "key custody", "operations/support", "disconnected continuity"], "outside": [], "inside_count": 6, "outside_count": 0, "control_coverage_pct": 100}, "decision": {"region_only": {"name": "region only", "inside": ["customer data"], "outside": ["metadata/config", "identity/control plane", "key custody", "operations/support", "disconnected continuity"], "inside_count": 1, "outside_count": 5, "control_coverage_pct": 17}, "key_custody": {"name": "region plus external keys", "inside": ["customer data", "key custody"], "outside": ["metadata/config", "identity/control plane", "operations/support", "disconnected continuity"], "inside_count": 2, "outside_count": 4, "control_coverage_pct": 33}, "bounded_ops": {"name": "bounded data and operations", "inside": ["customer data", "metadata/config", "key custody", "operations/support"], "outside": ["identity/control plane", "disconnected continuity"], "inside_count": 4, "outside_count": 2, "control_coverage_pct": 67}, "independent": {"name": "independent operating boundary", "inside": ["customer data", "metadata/config", "identity/control plane", "key custody", "operations/support", "disconnected continuity"], "outside": [], "inside_count": 6, "outside_count": 0, "control_coverage_pct": 100}, "rule": "map control dependencies to the stated sovereignty requirement"}}`

[Full runnable example](examples/distinguished-engineer.py).

Limits: This executed Python trace performs deterministic set comparison over six authored controls. It proves the displayed counts, not vendor behavior, legal compliance, data residency, operational autonomy, or suitability for any real workload.

## Explore (remaining exploration time)

Move the same six control dependencies from region-only placement to key custody, bounded operations, and an independent operating boundary. Predict which dependencies still cross the line before revealing each view.

Open distinguished-engineer.html for the executable model.

Model limits: This is an original local JavaScript teaching world driven by the same six authored controls as the executed Python replay. It does not inspect AWS, Azure, Google Cloud, contracts, laws, accounts, IAM, KMS, support access, network paths, or real data transfers. Its percentage is only coverage of this toy checklist—not a compliance, sovereignty, security, or legal score. Real requirements differ by jurisdiction, data class, service, configuration, contract, threat model, and customer behavior. Vendor offerings are not treated as equivalent, and selecting a sovereign product does not automatically govern connected systems or customer-initiated exports.

## Quiz (4 minutes)

1. Payment events stay in the required region, but metadata, identity, keys, operators, and continuity remain outside or unverified. What does the model conclude?
   - Residency is addressed, but operational sovereignty is not established
   - All six controls are satisfied because payload data is local
   - Encryption is unnecessary once a region is selected

2. Why should a Distinguished Engineer build a requirement-to-control matrix instead of accepting a sovereign-cloud label as the decision?
   - The required properties and documented exceptions differ, and customer configuration plus connected systems can change the boundary
   - Vendor documentation has no value
   - Every regulated workload must be air-gapped

3. When can the fourth toy view still fail in a real implementation?
   - When CI/CD, identity, telemetry, support, backups, clients, or customer-initiated exports cross the actual required boundary
   - Only when fewer than six labels appear in the diagram
   - Never; a 100% toy score is legal proof

4. Map one regulated data-platform workload across customer data, metadata/configuration, identity/control plane, key custody, operations/support, and disconnected continuity. Name the evidence owner for each row.
5. Write a sovereignty decision statement that distinguishes the legal requirement, required controls, selected provider capabilities, documented exceptions, customer-controlled exports, connected-system gaps, and residual risk owner.

<details><summary>Answer key — attempt first</summary>

1. Residency is addressed, but operational sovereignty is not established. The first view covers one authored control. Location of payload data does not answer who controls the other operating dependencies.

2. The required properties and documented exceptions differ, and customer configuration plus connected systems can change the boundary. Provider documentation supplies evidence. The architecture decision still needs the exact requirement, covered services, exceptions, customer actions, and end-to-end dependencies.

3. When CI/CD, identity, telemetry, support, backups, clients, or customer-initiated exports cross the actual required boundary. The toy closes six authored rows. A real system can have additional dependencies, different legal definitions, service-specific transfers, and misconfiguration.

</details>

## Sources

- [AWS News Blog: Opening the AWS European Sovereign Cloud](https://aws.amazon.com/blogs/aws/opening-the-aws-european-sovereign-cloud/) — AWS primary launch announcement published January 14, 2026 and checked December 21, 2026. It describes the separate EU infrastructure, partition, metadata, IAM, billing, personnel, support, connectivity, and continuity design.; checked 2026-12-21.
- [AWS whitepaper: European Sovereign Cloud design approach](https://docs.aws.amazon.com/whitepapers/latest/overview-aws-european-sovereign-cloud/design-approach.html) — Current AWS primary design documentation checked December 21, 2026. It distinguishes customer content, customer-created metadata, identity, operational data, networking, certificate authority, and customer-controlled transfers.; checked 2026-12-21.
- [Microsoft EU Data Boundary: Continuing data transfers](https://learn.microsoft.com/en-us/privacy/eudb/eu-data-boundary-transfers-for-all-services) — Microsoft primary documentation updated December 9, 2026 and checked December 21, 2026. It documents remote access, customer-initiated transfers, support, security, directory, network, and operational transfer cases.; checked 2026-12-21.
- [Google Cloud: Sovereign Controls by Partners overview](https://docs.cloud.google.com/sovereign-controls-by-partners/docs/overview) — Google Cloud primary documentation updated December 10, 2026 and checked December 21, 2026. It describes partner-operated data boundaries plus encryption and key-management controls.; checked 2026-12-21.
