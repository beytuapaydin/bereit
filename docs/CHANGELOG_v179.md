# v179 – Mensch & Belastung (BEREIT Human)
Base: v178. Local prototype. 29.11.2026.

- Activates the seventh Netzwerk module, preserving the existing six-item navigation and previous six Netzwerk modules.
- Eight entry points: Human Factors, Stress & Belastung, Müdigkeit & Erholung, Mentale Gesundheit, Team & Kameradschaft, Einsatznachsorge, Selbstreflexion, Hilfe finden.
- Twelve educational short texts, four fictional multiple-choice examples with explanatory feedback, three voluntary reflection prompts with no input fields, and seven official source links.
- Germany-specific assistance directory with THW ENT routing through the responsible organization, TelefonSeelsorge, 116117 and 112 for immediate danger/emergencies.
- No health screening, diagnosis, treatment, score, deployment authorisation, personnel profiling, export, analytics, persistence or sharing of reflection or case answers. No changes to Readiness or backups.
- Existing AI cover remains explicitly labeled. Source links require internet; the educational text is embedded in index.html. No new external dependency or API.
- Source files: src/human-v179.js and .css, embedded into index.html in line with inherited release architecture. Service-worker cache version incremented.

## Sources and review
Public pages consulted on 29.11.2026. Content is an original editorial learning draft, not an officially approved training resource or medical guidance. Each topic contains relevant source links.
- DGUV 205-038: https://publikationen.dguv.de/regelwerk/dguv-informationen/3846/leitfaden-psychosoziale-notfallversorgung-fuer-einsatzkraefte
- BBK FRT: https://www.bbk.bund.de/DE/Themen/Krisenmanagement/Mensch-und-Gesellschaft/Fachzentrum-Resilienz/fachzentrum-resilienz_node.html
- THW ENT: https://ov-bad-bergzabern.thw.de/einsatznachsorge-team-ent
- DGUV Arbeitszeit: https://www.dguv.de/de/praevention/themen-a-z/arbeitszeit/index.jsp
- DGUV Stressmanagement: https://topeins.dguv.de/gesundheitsschutz/stress-management/
- TelefonSeelsorge: https://www.telefonseelsorge.de/
- 116117: https://www.116117.de/de/aerztlicher-bereitschaftsdienst.php

## Limitations
German only; assistance contacts are for Germany. No local ENT telephone number is invented. No live chat, professional counseling, monitoring or mental-health intervention. No independent clinical or PSNV specialist review. No real phone calls were made. Browser tests use mocked storage and blocked service workers, and do not establish physical-device, live deployment, offline/PWA, or complete app regression success.
