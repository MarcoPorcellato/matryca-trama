"""One bounded Python-only measurement of the fictional November M1 fixture.

Run from the repository root with the existing workspace environment. This
does not launch a producer, browser, server, or graph reader. Timings are local
observations, not supported capacity or browser performance claims.
"""
import json
import platform
import resource
import sys
from time import perf_counter

from apps.synthetic_demo.scale_scenario import (
    FIXTURE_VERSION,
    FIXTURE_SEED,
    LAYOUT_VERSION,
    generate_fixture,
    map_fixture,
)
from trama_core.exploration import build_view


def main():
    started = perf_counter()
    graph = generate_fixture()
    generated = perf_counter()
    atlas = build_view(graph)
    laid_out = perf_counter()
    view = map_fixture(graph)
    mapped = perf_counter()
    membership = {
        page_id: community.id
        for community in atlas.communities
        for page_id in community.page_ids
    }
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    rss_bytes = peak if sys.platform == "darwin" else peak * 1024
    print(json.dumps({
        "measurement": "november-m1-python-only-v1",
        "fixture_version": FIXTURE_VERSION, "fixture_seed": FIXTURE_SEED,
        "layout_version": LAYOUT_VERSION,
        "platform": platform.system(), "machine": platform.machine(),
        "python": platform.python_version(),
        "source_pages": len(graph.pages), "source_references": len(graph.references),
        "atlas_pages": len(atlas.pages), "atlas_references": len(atlas.references),
        "communities": len(atlas.communities),
        "community_sizes": sorted(community.size for community in atlas.communities),
        "inter_community_references": sum(
            membership[edge.source_id] != membership[edge.target_id]
            for edge in atlas.references
        ),
        "generation_seconds": generated - started,
        "layout_seconds": laid_out - generated,
        "mapping_including_layout_seconds": mapped - laid_out,
        "browser_json_bytes": len(json.dumps(view).encode()),
        "process_peak_rss_bytes": rss_bytes,
        "memory_scope": "whole Python process including imports, fixture and mapping",
        "browser_first_usable_seconds": None, "browser_fps": None,
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
