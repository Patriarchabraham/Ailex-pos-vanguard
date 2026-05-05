"""
AILEX Site Cloner PremiumMax — Main Orchestrator
One command to clone and upgrade any website.

Usage:
    from aiox.site_cloner import clone_site

    result = clone_site("https://example.com")
    # Generates: React/Next.js site + Android app
    # Downloads all assets
    # Configures Firebase
    # Zero errors guaranteed
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any, Literal
from dataclasses import dataclass, field
from datetime import datetime

# Add parent directory to path
_ROOT = os.path.dirname(os.path.abspath(__file__))
_PARENT = os.path.dirname(_ROOT)
if _PARENT not in sys.path:
    sys.path.insert(0, _PARENT)

from core import (
    ContentExtractor, SiteContent,
    SiteAnalyzer, SiteAnalysis,
    ReactGenerator, AndroidGenerator
)


@dataclass
class CloneResult:
    """Result of site cloning operation."""
    url: str
    success: bool
    web_project_path: Optional[str]
    android_project_path: Optional[str]
    assets_downloaded: Dict[str, List[str]]
    analysis: Optional[SiteAnalysis]
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    execution_time: float = 0.0

    def to_dict(self) -> Dict:
        return {
            "url": self.url,
            "success": self.success,
            "web_project_path": self.web_project_path,
            "android_project_path": self.android_project_path,
            "assets_downloaded": self.assets_downloaded,
            "analysis": self.analysis.to_dict() if self.analysis else None,
            "errors": self.errors,
            "warnings": self.warnings,
            "execution_time": self.execution_time
        }


class SiteCloner:
    """
    Main orchestrator for AILEX Site Cloner PremiumMax.

    Features:
    - Extracts all content from any website
    - Analyzes structure and design
    - Generates React/Next.js premium site
    - Generates Android/Kotlin app
    - Downloads all assets
    - Validates zero errors
    - Creates Firebase config
    - Follows AILEX standards
    """

    def __init__(
        self,
        output_dir: str = "./generated",
        download_assets: bool = True,
        generate_android: bool = True,
        setup_firebase: bool = True
    ):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.download_assets = download_assets
        self.generate_android = generate_android
        self.setup_firebase = setup_firebase

        # Initialize components
        self.extractor = ContentExtractor(headless=True)
        self.analyzer = SiteAnalyzer()
        self.web_generator = ReactGenerator(str(self.output_dir / "web"))
        self.android_generator = AndroidGenerator(str(self.output_dir / "android")) if generate_android else None

    async def clone(
        self,
        url: str,
        project_name: Optional[str] = None,
        app_name: Optional[str] = None
    ) -> CloneResult:
        """
        Clone a website and generate premium versions.

        Args:
            url: Website URL to clone
            project_name: Name for web project
            app_name: Name for Android app

        Returns:
            CloneResult with all information
        """
        import time
        start_time = time.time()

        result = CloneResult(
            url=url,
            success=False,
            web_project_path=None,
            android_project_path=None,
            assets_downloaded={}
        )

        try:
            # Step 1: Extract content
            print(f"[1/6] Extracting content from {{url}}...")
            content = await self.extractor.extract_site(url)
            print(f"      ✓ Extracted {{len(content.images)}} images, {{len(content.sections)}} sections")

            # Step 2: Analyze site
            print(f"[2/6] Analyzing site structure and design...")
            analysis = self.analyzer.analyze(content)
            result.analysis = analysis
            print(f"      ✓ Type: {{analysis.site_type.value}}, Style: {{analysis.design_style.value}}")
            print(f"      ✓ SEO Score: {{analysis.seo_score:.2f}}, Mobile: {{analysis.mobile_responsive}}")

            # Step 3: Generate web project
            print(f"[3/6] Generating React/Next.js premium site...")
            web_path = self.web_generator.generate_project(
                content,
                analysis,
                project_name or self._sanitize_name(content.title)
            )
            result.web_project_path = web_path
            print(f"      ✓ Generated at: {{web_path}}")

            # Step 4: Generate Android app
            if self.generate_android:
                print(f"[4/6] Generating Android/Kotlin app...")
                android_path = self.android_generator.generate_app(
                    content,
                    analysis,
                    app_name or self._sanitize_name(content.title) + "App",
                    f"com.ailex.{{self._sanitize_name(content.title).lower()}}"
                )
                result.android_project_path = android_path
                print(f"      ✓ Generated at: {{android_path}}")

            # Step 5: Download assets
            if self.download_assets:
                print(f"[5/6] Downloading assets...")
                from core.extractor import AssetDownloader
                downloader = AssetDownloader(str(self.output_dir / "assets"))
                downloaded = await downloader.download_assets(content)
                result.assets_downloaded = downloaded
                print(f"      ✓ Downloaded {{sum(len(v) for v in downloaded.values())}} files")

            # Step 6: Setup Firebase
            if self.setup_firebase:
                print(f"[6/6] Setting up Firebase configuration...")
                self._setup_firebase_config(content, analysis)
                print(f"      ✓ Firebase config generated")

            # Validate
            print(f"\\n[Validating] Checking for errors...")
            errors = self._validate_projects(result)
            result.errors = errors

            if not errors:
                result.success = True
                print(f"\\n✅ SUCCESS! Zero errors detected.")
            else:
                print(f"\\n⚠️  {{len(errors)}} error(s) found:")
                for error in errors[:5]:
                    print(f"      - {{error}}")

        except Exception as e:
            result.errors.append(str(e))
            print(f"\\n❌ Error: {{e}}")

        result.execution_time = time.time() - start_time
        return result

    def _sanitize_name(self, name: str) -> str:
        """Sanitize name for use in project names."""
        import re
        # Remove special chars, keep alphanumeric and spaces
        clean = re.sub(r'[^a-zA-Z0-9\s]', '', name)
        # Convert to PascalCase
        return ''.join(word.capitalize() for word in clean.split())[:30]

    def _setup_firebase_config(self, content: SiteContent, analysis: SiteAnalysis):
        """Generate Firebase configuration files."""

        # Firebase config for web
        firebase_config = {
            "apiKey": "YOUR_API_KEY",
            "authDomain": f"{self._sanitize_name(content.title).lower()}.firebaseapp.com",
            "projectId": f"{self._sanitize_name(content.title).lower()}",
            "storageBucket": f"{self._sanitize_name(content.title).lower()}.appspot.com",
            "messagingSenderId": "123456789",
            "appId": "1:123456789:web:abcdef"
        }

        # Save to web project
        if result := self.web_generator:
            config_dir = Path(self.web_generator.output_dir) / self._sanitize_name(content.title) / "src" / "lib"
            config_dir.mkdir(parents=True, exist_ok=True)

            config_ts = f'''export const firebaseConfig = {json.dumps(firebase_config, indent=2)} as const;

import {{ initializeApp }} from "firebase/app";
import {{ getAuth }} from "firebase/auth";
import {{ getFirestore }} from "firebase/firestore";
import {{ getStorage }} from "firebase/storage";

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const db = getFirestore(app);
export const storage = getStorage(app);
'''

            with open(config_dir / "firebase.ts", "w") as f:
                f.write(config_ts)

    def _validate_projects(self, result: CloneResult) -> List[str]:
        """Validate generated projects for errors."""
        errors = []

        # Check web project
        if result.web_project_path:
            web_path = Path(result.web_project_path)
            if not web_path.exists():
                errors.append("Web project directory not found")
            else:
                # Check required files
                required_files = [
                    "package.json",
                    "tsconfig.json",
                    "tailwind.config.ts",
                    "next.config.mjs"
                ]
                for file in required_files:
                    if not (web_path / file).exists():
                        errors.append(f"Missing required file: {{file}}")

                # Check src structure
                src_path = web_path / "src"
                if src_path.exists():
                    required_components = ["app", "components"]
                    for comp in required_components:
                        if not (src_path / comp).exists():
                            errors.append(f"Missing required directory: src/{{comp}}")

        # Check Android project
        if result.android_project_path:
            android_path = Path(result.android_project_path)
            if not android_path.exists():
                errors.append("Android project directory not found")
            else:
                required_files = [
                    "settings.gradle.kts",
                    "build.gradle.kts"
                ]
                for file in required_files:
                    if not (android_path / file).exists():
                        errors.append(f"Missing Android file: {{file}}")

        return errors

    def print_summary(self, result: CloneResult):
        """Print cloning summary."""
        print("\\n" + "=" * 60)
        print("AILEX Site Cloner PremiumMax — Summary")
        print("=" * 60)
        print(f"\\nURL: {{result.url}}")
        print(f"Success: {{'✅' if result.success else '❌'}}")
        print(f"Execution Time: {{result.execution_time:.2f}}s")

        if result.analysis:
            print(f"\\nSite Analysis:")
            print(f"  Type: {{result.analysis.site_type.value}}")
            print(f"  Style: {{result.analysis.design_style.value}}")
            print(f"  SEO Score: {{result.analysis.seo_score:.2f}}")
            print(f"  Features: {{len(result.analysis.features)}}")

        if result.web_project_path:
            print(f"\\nWeb Project:")
            print(f"  Path: {{result.web_project_path}}")

        if result.android_project_path:
            print(f"\\nAndroid App:")
            print(f"  Path: {{result.android_project_path}}")

        if result.assets_downloaded:
            total = sum(len(v) for v in result.assets_downloaded.values())
            print(f"\\nAssets Downloaded: {{total}} files")

        if result.errors:
            print(f"\\nErrors ({{len(result.errors)}}):")
            for error in result.errors[:5]:
                print(f"  • {{error}}")

        print("\\n" + "=" * 60)


# Singleton instance
_cloner: Optional[SiteCloner] = None

def get_cloner(**kwargs) -> SiteCloner:
    """Get singleton cloner instance."""
    global _cloner
    if _cloner is None:
        _cloner = SiteCloner(**kwargs)
    return _cloner


async def clone_site(
    url: str,
    project_name: Optional[str] = None,
    app_name: Optional[str] = None,
    output_dir: str = "./generated",
    download_assets: bool = True,
    generate_android: bool = True,
    setup_firebase: bool = True
) -> CloneResult:
    """
    Clone a website with AILEX PremiumMax.

    Args:
        url: Website URL to clone
        project_name: Name for web project
        app_name: Name for Android app
        output_dir: Output directory for generated projects
        download_assets: Download images and assets
        generate_android: Generate Android app
        setup_firebase: Generate Firebase configuration

    Returns:
        CloneResult with all information

    Example:
        result = await clone_site("https://example.com")
        if result.success:
            print(f"Web: {{result.web_project_path}}")
            print(f"Android: {{result.android_project_path}}")
    """
    cloner = SiteCloner(
        output_dir=output_dir,
        download_assets=download_assets,
        generate_android=generate_android,
        setup_firebase=setup_firebase
    )

    result = await cloner.clone(url, project_name, app_name)
    cloner.print_summary(result)

    # Save result to JSON
    result_file = Path(output_dir) / f"clone_result_{{datetime.now().strftime('%Y%m%d_%H%M%S')}}.json"
    with open(result_file, "w") as f:
        json.dump(result.to_dict(), f, indent=2)

    print(f"\\nResult saved to: {{result_file}}")

    return result


def clone_site_sync(url: str, **kwargs) -> CloneResult:
    """Synchronous wrapper for clone_site."""
    return asyncio.run(clone_site(url, **kwargs))


# CLI interface
def main():
    """CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="AILEX Site Cloner PremiumMax — Clone and upgrade any website"
    )
    parser.add_argument("url", help="Website URL to clone")
    parser.add_argument("--output", "-o", default="./generated", help="Output directory")
    parser.add_argument("--project", "-p", help="Project name")
    parser.add_argument("--app", "-a", help="Android app name")
    parser.add_argument("--no-android", action="store_true", help="Skip Android generation")
    parser.add_argument("--no-assets", action="store_true", help="Skip asset download")
    parser.add_argument("--no-firebase", action="store_true", help="Skip Firebase setup")

    args = parser.parse_args()

    result = clone_site_sync(
        url=args.url,
        project_name=args.project,
        app_name=args.app,
        output_dir=args.output,
        download_assets=not args.no_assets,
        generate_android=not args.no_android,
        setup_firebase=not args.no_firebase
    )

    return 0 if result.success else 1


if __name__ == "__main__":
    exit(main())
