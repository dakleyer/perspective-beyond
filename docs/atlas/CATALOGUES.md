# Optional catalogue boundaries for Mind Atlas

Candidate 1.0.0-rc.1. The existing viewer is unchanged until an integrator opts in.
Use one copy of positioning.mjs and session-config.mjs with catalogues.mjs.
Each site publishes its own immutable graph and viewer. Keep private datasets, drafts,
internal URLs and unpublished crosswalks outside every public build, including Git history.
Only use reviewed public registry metadata. A visibility flag cannot sanitize a dataset.

Each registry entry contains id, version, visibility (public), viewer (HTTPS URL pinned
to that release, supporting posicionamiento) and ids (published local node IDs).
A bridge carries from, source, sourceVersion, to, target, targetVersion, status,
kind (context, method, case, reference) and a public reason. Review targets and
reasons before release. Never infer bridges from labels, coincident IDs or links.
Only supply public approved bridges to the deployment. Use a separate record for reverse travel.

    import {publicReader} from './catalogues.mjs';
    const reader = publicReader(localId, registry, approvedBridges);
    const {view, related} = reader.position(localGraph, parsedRequest);

Use the existing readPosition parser on the local graph only. Render view as before.
For other local graph shapes use reader.decorate({nodes: visibleNodes}) after local validation.
Render related separately as links with textContent for reasons and the returned URL as href.
Do not fetch a target automatically. Do not copy weights, source ratings or visitor questions.
Resolve authority at the destination for each claim. Invalid registry data or stale approved
bridges fail validation. Keep the last validated release until reviewed again.
Test with node --test tests/catalogues.test.mjs. Test both destination viewers before enabling.
For WordPress rebuild the publication package and revision manifest including the modules.
A repository change alone does not update an installed package.
