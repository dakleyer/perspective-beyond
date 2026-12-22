# Optional reading history · walk-v1

This extension uses the existing positioning-v1.3 selector. Existing calls, URLs, tag weights, graph files and reading costs stay unchanged. A site can adopt the extension independently of its viewer. No external publication is configured by default.

## Read the graph

    import { publicAtlas, reviewAffected } from './positioning.mjs';
    const atlas = publicAtlas(graph, {
      id: 'perspective-beyond', visibility: 'public',
      edition: graph.edition, revision: releaseId
    });
    const {view, related, step} = atlas.read(new URLSearchParams('posicionamiento=GH044'));

Load a trusted graph once per immutable release. The publisher verifies the artifact and supplies a unique release ID, such as its Git commit. Treat the graph and its returned references as read-only. The reader checks edition and identities. It cannot authenticate an artifact or its issuer. A second site uses the same module and graph-v1 shape. An ID is local to its publication and revision. An entity can belong to several clusters.

## Keep the step with the participant

    const record = step({
      walk:'example', step:'one', producer:'reader', process:'title lookup',
      question:'What is the title?', scope:'GH044 title', capability:'catalogue',
      observedAt:new Date().toISOString(), consumer:'reviewer'
    }, [{
      id:'claim1', space:'perspective-beyond', revision:releaseId,
      node:'GH044', locator:'title', evidence:'GH044 catalogue record',
      role:'A', basis:'literal lookup', profileVersion:'title/1',
      subjectScope:'GH044 title', issuer:'catalogue reader',
      nativeResult:view.selection.find(n=>n.id==='GH044').title, state:'reported'
    }]);

A step records a process result (A), its basis, limits or characterized reserve (B), a grounded exploration frontier (C), or a material effect beyond effective evaluation (D). Use UNRESOLVED when no role is justified. The caller supplies and substantiates these judgments. An empty claims list records no assessment. The same source can support multiple claims. Missing qualifiers remain UNKNOWN. The six-part core preserves the native result including false and zero. Selection does not confer authority.

For the next step give a fresh step ID and the prior ID in parent. Include deadline, decision owner, validity and re-entry criteria in the private frame where needed. Keep history and evidence outside public URLs and shared graphs. No persistence or network calls are performed by this module. Only nodes in the actual reading and their incident reading-route edges may be cited. The diagram can be smaller. The budget counts reading text only. Coverage remains unknown even when the reachable set fits.

## Review a change

    reviewAffected({order:'G'}, {order:'U'}, {
      basis:['order','mandate'], payment:['basis'], custody:['finding']
    }); // ['basis','order','payment']

Supply revision strings for material observations, relation IDs and scope bindings, plus the union of previous and current dependencies. The result identifies what to revisit. It cannot discover an omitted dependency, validate the authority chain, decide a payment or establish the outcome of an experiment.

## Connect publications

Optional arguments three and four to publicAtlas are arrays of target manifests and directed bridges. A target declares id, revision, visibility 'public', HTTPS viewer and published node ids. An approved bridge binds from, to, source, target, sourceRevision, targetRevision, kind, condition, evidence (HTTPS) and review (review reference). Use publisher-controlled inputs. A federated reading lists reviewed links separately and passes only the target ID. Recheck the target release before relying on it. Closed and porous readings retain the existing graph scope. Porous uses a recorded in-graph bridge. Never import another site's authority, private conversation or local history.

Run node --test tests/atlas-walk.test.mjs from the repository root. To revert an integration use readPosition and positionMap directly. No catalogue rewrite is required.
