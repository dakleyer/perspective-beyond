# Atlas navigation

Run `python atlas_portal.py` from the repository root after changing routes, concepts or dialogue records. The main build calls the same renderer after the concept pages. The public reader and its source graph remain separate.

1. Source records live in data/sources.json and the public dialogue collection. Each record keeps its own URL.
2. Concept IDs, definitions and directed edges come from data/concepts.json, data/relations.json and docs/atlas/dialogos/publico.json. Check all IDs against the reader index. An article or keyword never creates an inferred conceptual edge.
3. Edit routes.txt with a domain, name, language, starter question and initial ID. Each subsequent topic has one primary and optionally more related IDs. These are editorial reading paths. Multiple phrases can lead to one concept. A new approved definition belongs in the source records.
4. Generated HTML provides a site project, main concepts, an A–Z directory and ordinary links to records. JavaScript adds in-place exploration and SVG export. Use the record URL for citations. The expanded map includes evidence beyond concept-to-concept edges.
5. The integrations/atlas folder contains ready-to-use HTML snippets and the matching WordPress adapter. Copy the PHP file and menus.json together into a plugin directory. Use [perspective_beyond] or opt into one existing menu location with the pb_atlas_menu_location filter. No remote requests or menu changes on activation. Hosts outside the registry render nothing. For static sites include the domain HTML fragment at build time. For CMS menu editors use the three links in that fragment. Refresh the installed menu data when changing domains or URLs.

Before deployment run python atlas_ui/check.py. Check the graph with JavaScript enabled, then follow A–Z and topic links without it. Preserve entity boundaries, source attributions and the existing reader. No rankings or private editorial notes are included.
