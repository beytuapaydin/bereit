# v161 — Visual Cards (Testbuild)

Base: BEREIT v160. Six Start shortcuts and seven Netzwerk modules now use 13 distinct, topic-specific AI illustrations. Existing German/English titles, navigation handlers, training functionality, and planned statuses remain in place. The collaboration card's German description was shortened for legibility. Network detail pages reuse their corresponding cover. A separate convoy image illustrates the home Network entry.

Illustrations are fictional, not incident photographs or validated technical instructions. WebP images are embedded in index.html to avoid new image requests. No new storage keys, services or dependencies. Cache name and BUILD.json updated. The pre-existing single-file HTML delivery approach was retained; source/build synchronization is not addressed by this patch.

## Verification
- cards-v161-smoke.py: 51 checks passed (320/390 dark, 430 light).
- praxis-v160-smoke.py: 57 checks passed.
- learning-v159-smoke.py: 60 checks passed.
- Total 168 successful smoke-test checks. Not 168 independent end-to-end scenarios.
- Browser tests use in-memory storage. Live GitHub Pages, real devices, service-worker lifecycle, offline, persistent storage and full legacy regression not tested.

Deployment: replace index.html, sw.js, BUILD.json together. Documentation and test script optional for deployment. No app data deletion required.
