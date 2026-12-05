# Game design — Digital Nusantara
Build an Indonesian IT company from a single technician to national infrastructure provider. City-builder camera, engineering simulation, business tycoon and light life simulation. Playable and rewarding for casual players; optional technical depth. Browser first, not a quiz or SaaS dashboard.

## Core loop
Survey → plan → buy/install → configure → test/activate → monitor → handle tickets/incidents → collect revenue → reinvest → unlock regions and industries. Jobs take time and shared crew capacity. Capacity, availability, costs and reputation matter. Failures should be diagnosable, not random punishment.

## Progression
Career starts with Rp5m, home customers and 100 Mbps uplink. 17 existing contracts across RT/RW, company, data center, DevOps/SRE, cloud, security and national infrastructure. Sandbox starts with Rp30m and a prebuilt network; explicitly warn that it replaces current save. Do not require sandbox to progress career. Global 3D world and deeper city expansion remain future scope.

Long-term pacing target (proposed, not measured): [400–600 active hours to national infrastructure; 800–1,200 hours for optional mastery](LONG_TERM_PROGRESSION.md). Expand meaningful grinding decisions, automation and portfolio goals without artificial real-world waits or resetting saves.

## Industry contracts
Retain 12 B2B contracts: warung, coffee shop, QRIS/POS, minimarket, logistics, school, clinic, hotel, bank branch, hospital, bank HQ, payment/e-commerce. Different capacity, access, security, SLA, applications and failure scenarios. FTTH, dedicated and dual uplink; VLAN, VPN, firewall, QoS and independent backup as applicable. Shared network and application resources. No real payment processing; fictional rates and compliance abstraction.

Planned depth for the existing Pasar Digital Indonesia contract: [E-commerce network operations](ECOMMERCE_NETWORK.md), including commissioning, flash sale capacity, warehouse VPN and independent failover. Not shipped; preserve the 12 contract IDs.

## Engineering gameplay
Residential survey, ODP capacity, fiber links, configuration, activation; network faults and redundancy. Company inventory and hires. DC host/rack CPU/RAM/storage, UPS/cooling and VM capacity. Deployment, replicas, pipeline, monitoring, logs, alerting, rollback, RCA and MTTR. Cloud DB/load balancer, SOC defensive incidents. National regional DCs and backbone. Keep visual and numerical states coherent.

Planned: [cloud provider partnerships and in-game ads](CLOUD_PARTNERS_ADS.md). Compare fictional cloud leases vs own DC, hybrid workload and incidents, office marketing leads, and managed merchant ad delivery. No real ads or provider APIs.

## Human gameplay
Residents have personalities, mood, bills, discount, reputation. Eight existing events: weak WiFi, gamer latency, billing, competitor offers, outage, congestion, hotspot event and roadwork. Humor grounded in Indonesian daily life, not harassment or caricature. Wrong diagnoses have consequences; genuine technical incidents must recover technically. Future: technician leave, sales overpromises, Friday release, viral complaints, actual churn, seasonal demand and tenders. Distinguish planned from shipped.

## Non-negotiables
No instant free customers, no meaningless click-to-win, no simulated success independent of infrastructure, no opaque punishment. Explain why a contract fails. Preserve casual accessibility and technical realism at an appropriate abstraction level.
