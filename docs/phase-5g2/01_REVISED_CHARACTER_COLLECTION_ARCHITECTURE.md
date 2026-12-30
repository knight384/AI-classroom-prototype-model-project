# 01 Revised Character Collection Architecture

The [release manifest](../../apps/api/classroom/characters/collections.py) separates collection ID, character ID and approved G1 method. Use the pair for stable references. A category describes the character. A method describes presentation. Repeated local IDs in different collections are valid. There is no roster size limit. Tests combine 500 synthetic entries and seven originals. External releases are excluded by the exporter even when a record claims clearance.

This supersedes the single-pack assumption. No new endpoints or preference tables. The interface reserves pairs for future favorites and recent guides. No behavioral tracking.
