"""
Module to assist exclude certain files being processed by plugin.

Inspired by https://github.com/apenwarr/mkdocs-exclude
"""

import fnmatch
import os
from typing import List


def exclude(path: str, exclude_patterns: List[str]) -> bool:
    """
    Check if a path should be excluded based on a list of patterns.

    Pattern semantics:
      - ``"index.md"`` or ``"*.md"`` – exact / glob match against the full
        path (standard :func:`fnmatch.fnmatch` behaviour).
      - ``"dir/"`` (trailing slash) – matches everything *under* that
        directory, e.g. ``dir/page.md``.  It also matches the directory
        entry itself (``dir``).
      - ``"dir"`` (bare name, no trailing slash, no glob chars) – matches
        the page/entry ``dir`` exactly **and** everything under ``dir/``.
        It must **not** match paths that merely share a common prefix
        such as ``dir-guide/index.md``.

    Args:
        path: The path to check
        exclude_patterns: List of glob patterns to exclude

    Returns:
        True if the path should be excluded, False otherwise
    """
    assert isinstance(path, str)
    assert isinstance(exclude_patterns, list)

    if not exclude_patterns:
        return False

    # Normalize path separators to handle both Windows and Unix paths
    path = path.replace("\\", "/")

    for pattern in exclude_patterns:
        # Normalize pattern separators
        pattern = pattern.replace("\\", "/")

        # --- 1. Directory patterns (trailing "/") -------------------------
        if pattern.endswith("/"):
            dir_prefix = pattern  # e.g. "api/"
            # Match anything *inside* the directory …
            if path.startswith(dir_prefix):
                return True
            # … or the directory entry itself (path == "api" for pattern "api/")
            if path == pattern[:-1]:
                return True
            continue

        # --- 2. Direct glob / exact match against the full path ----------
        if fnmatch.fnmatch(path, pattern):
            return True

        # --- 3. Bare-name directory match ---------------------------------
        # A pattern like "api" (no wildcards, no trailing slash) should also
        # exclude every page *under* the "api/" directory, but must NOT
        # exclude paths that merely share a string prefix (e.g.
        # "api-guide/index.md").
        #
        # We walk the ancestor components of the path and check for an
        # exact match against the pattern.  Using exact equality (rather
        # than fnmatch or startswith) prevents prefix collisions.
        if "/" in path:
            parts = path.split("/")
            for i in range(1, len(parts)):
                ancestor = "/".join(parts[:i])
                if ancestor == pattern:
                    return True

    return False
