# GTL Enhanced 4.2 — localization source (local RC1)

The existing 4.0.2 release is preserved. 4.2 candidate is not published.

- Base quest translation files are in GregTech-Leisure-Enhanced-4.2 and en_us/GregTech-Leisure-Enhanced-4.2. They include the external GTL-Supb chapter.
- GTL-EL and HK3GTL load embedded chapter assets automatically. The localized templates here replace only the matching entries in the exact provided JARs; preserve all other entries and CRCs. Do not copy GTL-EL's templated branches directly into the runtime chapter directory.
- Resourcepack source contains PT-BR existing translations, 984 localized tooltip keys from the five updated/new JARs, and EN corrections for AdvancedHatch's Chinese-only English strings. Other untranslated GUI/item keys fall back to native English; no claim of entire mod language translation.
- Use the official 4.2 source, Minecraft 1.20.1, Forge 47.4.16, Java 21. Supplied addons: GTL-EL 0.2.9, Supb 5.9.2, HK3GTL 1.4.15, quest relay 1.0.1 and Supb quest 2.0. Add Configuration 2.2.1 explicitly; Flashback is private and excluded.
- Source inventory contains mod hashes. Client archives preserve the upstream Modrinth manifest files and dependencies; server includes the official Forge installer and startup scripts, with Ultimine Rewind and Jade restored.
- Original Chinese texts and exact native mechanics are preserved. Quest chapter IDs, tasks, rewards, dependencies, layout, NBT and embedded click actions are preserved. Two Chinese credit fields keep proper names. The outdated Joint Factory 30-assembly hint is clarified in PT/EN using the official 4.2 tooltip's 33-assembly capacity.

Server source has passed normal world creation, normal reopening, and Skyblock creation. Full localized runtime and client-side visual/authenticated connection QA remain required before public release. No release assets are tracked in git.
