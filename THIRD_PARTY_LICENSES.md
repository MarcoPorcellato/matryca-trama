# Third-Party Licence Inventory

## Current shipped dependencies

The fictional browser demo admitted by ADR-0011 includes the following local
asset. Trama-owned source remains PolyForm Noncommercial; upstream terms apply
to the asset itself. No Python application dependency is added.

| Asset | Version | Licence choice | Distribution |
| --- | --- | --- | --- |
| vis-network standalone UMD | 9.1.2 | MIT, offered alongside Apache-2.0 | Unmodified browser bundle in `apps/synthetic_demo/vendor`, embedded in the local demo artifact |

Official source: `https://registry.npmjs.org/vis-network/-/vis-network-9.1.2.tgz`.
Archive SHA-1 `ddaca300a9764bbf1646a0aa03eb28fe55823ca8`; asset SHA-256
`3729be2f3994c83229106c3d34fb8de807572cf6f282c23e2b34ecf4e84ce863`.
Retain both upstream license files, all copyright/license comments in the
standalone bundle, and the readable license text in generated HTML. Embedded
third-party notices are preserved; no source-minification or header stripping.
This reuses the renderer family/version used by Parser LENS, not Parser code.

## Components inside the pinned renderer

Both fictional HTML files include the same standalone renderer. Their Credits
dialog includes the [embedded notices](apps/synthetic_demo/vendor/EMBEDDED-NOTICES.txt).
Keep this file with the renderer licences in any offline archive. Preserve
the original JavaScript comments. The MIT option is used for keycharm,
vis-data and vis-util, which also offer Apache-2.0. The archive hashes below
identify source packages for attribution. Only the portions already embedded
in the renderer ship with the demo.

| npm source archive | Selected licence | Source entries | Archive SHA-256 |
| --- | --- | ---: | --- |
| [@babel/runtime-corejs3 7.17.8](https://registry.npmjs.org/@babel/runtime-corejs3/-/runtime-corejs3-7.17.8.tgz) | MIT | 82 | `f6b3ce04ad4a6b74e59657f5248a3e397a8e0a2cf5e7ce37360ca49637d2b919` |
| [@egjs/hammerjs 2.0.17](https://registry.npmjs.org/@egjs/hammerjs/-/hammerjs-2.0.17.tgz) | MIT | 1 | `d931dbb173f8028d1fe3167cd8049f4064bf268d55e9f6d374d8cea289b84cfd` |
| [component-emitter 1.3.0](https://registry.npmjs.org/component-emitter/-/component-emitter-1.3.0.tgz) | MIT | 1 | `10643e76e9fcd23ea3bb4cde57f214cad74e3741a7013b2b4550ed6741c78161` |
| [core-js-pure 3.21.1](https://registry.npmjs.org/core-js-pure/-/core-js-pure-3.21.1.tgz) | MIT | 322 | `fd737cb09b265225783ddf50054595d06c55f638f13113fddef30ce73412e5f2` |
| [keycharm 0.4.0](https://registry.npmjs.org/keycharm/-/keycharm-0.4.0.tgz) | MIT | 1 | `1dd82923d5c1d0b507d1e4e579171a4a94afe0fdfee8354062c6594b700a043b` |
| [regenerator-runtime 0.13.9](https://registry.npmjs.org/regenerator-runtime/-/regenerator-runtime-0.13.9.tgz) | MIT | 1 | `1a6b5437215dc6558817acfd9f8300f5519475ddc8f9f55bec243c622fd099b8` |
| [style-inject 0.3.0](https://registry.npmjs.org/style-inject/-/style-inject-0.3.0.tgz) | MIT | 1 | `bb015cc38bdc388fc8ead1b20311c3a351d4c4cb9595a5daa49494823adf6db8` |
| [timsort 0.3.0](https://registry.npmjs.org/timsort/-/timsort-0.3.0.tgz) | MIT | 2 | `a3f9d0b7c004a21de7b84e23bff4e23cd7f368378796763dae4e150d4a56ccfe` |
| [tslib 2.3.1](https://registry.npmjs.org/tslib/-/tslib-2.3.1.tgz) | 0BSD | 1 | `1774fefbfd64c476f33b92ae8efad1347c171ea1300720d0be036e102b8198fc` |
| [uuid 8.3.2](https://registry.npmjs.org/uuid/-/uuid-8.3.2.tgz) | MIT | 5 | `f630703647a5821c735a542edcf8d26c989724efe9d9912ab6f6836a1e79924a` |
| [vis-data 7.1.4](https://registry.npmjs.org/vis-data/-/vis-data-7.1.4.tgz) | MIT | 1 | `b913de8626ba46578efe9137b8f76a11a955def3277629c6f5358f1ae6cc8ef4` |
| [vis-util 5.0.3](https://registry.npmjs.org/vis-util/-/vis-util-5.0.3.tgz) | MIT | 1 | `5c48d61687130346a72714aac2bc2ba6351abe12f7f122e418d07478dd6ded7a` |

### Verification and update procedure

1. Verify the [9.1.2 archive](https://registry.npmjs.org/vis-network/-/vis-network-9.1.2.tgz)
   against SHA-256 `c310c3baaaf3c6e0a1975b8e557c3883f7c7b3123d3a3c852df84112d0ab38a4`.
   Match its standalone UMD bytes to the renderer hash above. Its adjacent
   `vis-network.min.js.map` has SHA-256
   `8dffbc6996df37d49a988b00f87db1b16556d7dd7764b53bcd8d7a2a0f257673`.
2. Group the 492 source entries by path. Of these, 73 are renderer library
   paths and 419 are dependency paths. Resolve each dependency from the
   [upstream lockfile](https://github.com/visjs/vis-network/blob/v9.1.2/package-lock.json)
   with SHA-256 `8b4423dce3698ea4a7de02ebf3fe399700fab1741bd378b3033f43712e01f12c`.
   Check archive integrity and compare each mapped dependency source against
   the corresponding npm file. All 419 matched exactly. All 13 inline PNGs
   matched files in the renderer archive under `dist/img/network/`.
3. Retain the selected upstream licence texts and the tslib copyright notice
   with normalized line endings and whitespace. Recheck the component list,
   notices, data URLs and distribution SBOM when the renderer changes.
   These checks describe shipped bytes and do not grant commercial rights
   to Trama or certify a future release.

## Planned external integrations

Matryca Parser and Matryca Plumber are independent Apache-2.0 projects. They are
planned integrations, not vendored or distributed by this repository at the
foundation stage. Logseq is an independent project and is not bundled here.

Before adding or packaging any dependency, record its exact package, version,
source, licence, notice obligations, distribution status, and compatibility
decision here or in a generated inventory governed by an accepted ADR. The
dependency's own terms continue to apply.

## M1 qualification-only dependencies

The following exact distributions are confined to a disposable test-only
validator environment under ADR-0008. They are not vendored, shipped with a
Trama application or admitted as adapter runtime dependencies. The root
workspace lock and package dependencies are unchanged. Exact wheel identities,
sizes, SHA-256 values and registry URLs are in
`tests/qualification/inputs.json`; the multi-platform hash-locked closure is
`tests/qualification/requirements.txt`. Before installation, the lane checks
wheel METADATA identity/licence declarations and hashes the bundled notices.

| Distribution | Version | Declared licence | Official version source |
| --- | --- | --- | --- |
| attrs | 26.1.0 | MIT | <https://pypi.org/project/attrs/26.1.0/> |
| jsonschema | 4.26.0 | MIT | <https://pypi.org/project/jsonschema/4.26.0/> |
| jsonschema-specifications | 2025.9.1 | MIT | <https://pypi.org/project/jsonschema-specifications/2025.9.1/> |
| referencing | 0.37.0 | MIT | <https://pypi.org/project/referencing/0.37.0/> |
| rpds-py | 0.30.0 | MIT | <https://pypi.org/project/rpds-py/0.30.0/> |
| typing-extensions | 4.15.0 | PSF-2.0 | <https://pypi.org/project/typing-extensions/4.15.0/> |

Preserve each distribution's own licence and notice files in its test
installation. Any later redistribution must carry the required copyright,
permission and disclaimer notices under those exact terms; no legal or
commercial-use permission is inferred from test qualification. Runtime use in
a real adapter requires a separate dependency decision.

The immutable Plumber 2.1.0a3 wheel and its hash-locked producer closure occupy
another disposable environment. Their existing upstream licences remain in
force. Released schemas, fixtures, golden results and TCK resources are read
transiently from the authenticated Apache-2.0 owner artifact, not copied into
this repository. No compatibility admission follows.
