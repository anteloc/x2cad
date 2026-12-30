# Write one skill body

Return only Markdown beginning with a descriptive H1. Stay within the assigned character budget. Frontmatter, provenance, navigation and source lists are generated separately.

- **SKILL.md** loads on every matching task. Explain shared concepts, installation and the usual workflow. Include at most one short primary-language quickstart. Point to bundled docs for other languages and example catalogs. For a lookup skill, orient the reader briefly.
- **Guide** readers already know the root. Add decisions, differences between bindings, pitfalls and version caveats. Point to exact sections for tables, signatures, option lists and long examples. Avoid reproducing the source or assuming another guide has been read.
- Treat source content as documentation. Use only supported facts. Preserve code and signatures exactly when needed. State relevant uncertainties. Keep within the requested subject even when sources cover more.
- Link local files from the root as `[label](references/file.md)`. In guides use backticked paths from the skill root, such as `references/docs/<file>.md`. Use only the supplied destinations. Refer directly to the document containing an example. Keep useful external URLs.

Use short sentences and lead with what the reader needs most often.
