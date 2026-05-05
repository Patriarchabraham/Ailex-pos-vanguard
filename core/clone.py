#!/usr/bin/env python3
"""
AILEX Site Cloner PremiumMax — CLI
Clone any website into premium React + Android app.

Usage:
    python ~/.aiox-core/clone.py https://example.com
    python ~/.aiox-core/clone.py https://example.com --output ./my-site
    python ~/.aiox-core/clone.py https://example.com --no-android
"""
import sys
import os

# Add site_cloner to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from site_cloner.site_cloner import clone_site_sync

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python clone.py <url> [options]")
        print("\\nOptions:")
        print("  --output, -o     Output directory (default: ./generated)")
        print("  --project, -p    Project name")
        print("  --app, -a        Android app name")
        print("  --no-android     Skip Android generation")
        print("  --no-assets      Skip asset download")
        print("  --no-firebase    Skip Firebase setup")
        sys.exit(1)

    url = sys.argv[1]

    # Parse simple arguments
    kwargs = {"output_dir": "./generated"}
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] in ["--output", "-o"]:
            kwargs["output_dir"] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] in ["--project", "-p"]:
            kwargs["project_name"] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] in ["--app", "-a"]:
            kwargs["app_name"] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--no-android":
            kwargs["generate_android"] = False
            i += 1
        elif sys.argv[i] == "--no-assets":
            kwargs["download_assets"] = False
            i += 1
        elif sys.argv[i] == "--no-firebase":
            kwargs["setup_firebase"] = False
            i += 1
        else:
            i += 1

    print("🚀 AILEX Site Cloner PremiumMax")
    print("=" * 50)

    result = clone_site_sync(url, **kwargs)

    if result.success:
        print(f"\\n✅ Done! Check: {{kwargs['output_dir']}}")
        sys.exit(0)
    else:
        print(f"\\n❌ Failed with {{len(result.errors)}} error(s)")
        sys.exit(1)
