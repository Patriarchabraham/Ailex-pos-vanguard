"""
AILEX Site Cloner PremiumMax — Content Extractor
Extracts ALL content from any website: text, images, structure, assets.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlparse
import hashlib
from pathlib import Path

try:
    from playwright.async_api import async_playwright, Page, Browser
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False


@dataclass
class SiteContent:
    """Complete site content."""
    url: str
    title: str
    description: str
    html: str
    text: str
    sections: List[Dict[str, Any]]
    images: List[Dict[str, str]]
    videos: List[Dict[str, str]]
    links: List[Dict[str, str]]
    styles: List[Dict[str, str]]
    scripts: List[Dict[str, str]]
    metadata: Dict[str, Any]
    assets: Dict[str, List[str]] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return {
            "url": self.url,
            "title": self.title,
            "description": self.description,
            "html": self.html,
            "text": self.text,
            "sections": self.sections,
            "images": self.images,
            "videos": self.images,
            "links": self.links,
            "styles": self.styles,
            "scripts": self.scripts,
            "metadata": self.metadata,
            "assets": self.assets
        }


class ContentExtractor:
    """
    Extracts complete content from websites.

    Features:
    - Full page rendering (JS execution)
    - All text content extraction
    - Image URLs with alt text
    - Video embeds
    - Internal/external links
    - CSS stylesheets
    - JavaScript files
    - Meta tags
    - Structured data (JSON-LD)
    - Asset discovery
    """

    def __init__(self, headless: bool = True):
        self.headless = headless
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 AILEX-PremiumMax/1.0"

    async def extract_site(self, url: str, wait_for_load: float = 2.0) -> SiteContent:
        """
        Extract complete content from a website.

        Args:
            url: Website URL
            wait_for_load: Seconds to wait for page load

        Returns:
            SiteContent with all data
        """
        if PLAYWRIGHT_AVAILABLE:
            return await self._extract_with_playwright(url, wait_for_load)
        else:
            return await self._extract_with_fallback(url)

    async def _extract_with_playwright(self, url: str, wait_for_load: float) -> SiteContent:
        """Extract using Playwright for full JS rendering."""

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page(user_agent=self.user_agent)

            try:
                await page.goto(url, wait_until="networkidle", timeout=30000)
                await asyncio.sleep(wait_for_load)

                # Extract all content
                title = await page.title()
                html = await page.content()

                # Meta tags
                metadata = await page.evaluate("""() => {
                    const meta = {};
                    document.querySelectorAll('meta').forEach(m => {
                        const name = m.name || m.property || m.getAttribute('http-equiv');
                        if (name) meta[name] = m.content;
                    });
                    return meta;
                }""")

                # Description
                description = metadata.get("description", "")

                # Text content (clean)
                text = await page.evaluate("""() => {
                    return document.body.innerText;
                }""")

                # Sections (by headings)
                sections = await page.evaluate("""() => {
                    const sections = [];
                    const headings = document.querySelectorAll('h1, h2, h3, h4, h5, h6');
                    headings.forEach(h => {
                        const section = {
                            tag: h.tagName,
                            text: h.innerText.trim(),
                            level: parseInt(h.tagName[1])
                        };
                        sections.push(section);
                    });
                    return sections;
                }""")

                # Images
                images = await page.evaluate("""() => {
                    const imgs = [];
                    document.querySelectorAll('img').forEach(img => {
                        imgs.push({
                            src: img.src,
                            alt: img.alt || "",
                            width: img.width,
                            height: img.height
                        });
                    });
                    return imgs;
                }""")

                # Videos
                videos = await page.evaluate("""() => {
                    const vids = [];
                    document.querySelectorAll('video, iframe').forEach(v => {
                        if (v.tagName === 'VIDEO') {
                            vids.push({
                                type: 'video',
                                src: v.src || '',
                                poster: v.poster || ''
                            });
                        } else {
                            const src = v.src || '';
                            if (src.includes('youtube') || src.includes('vimeo')) {
                                vids.push({
                                    type: 'iframe',
                                    src: src,
                                    provider: 'youtube' if src.includes('youtube') else 'vimeo'
                                });
                            }
                        }
                    });
                    return vids;
                }""")

                # Links
                links = await page.evaluate("""() => {
                    const lnks = [];
                    document.querySelectorAll('a[href]').forEach(a => {
                        lnks.push({
                            href: a.href,
                            text: a.innerText.trim(),
                            title: a.title || ''
                        });
                    });
                    return lnks;
                }""")

                # Stylesheets
                styles = await page.evaluate("""() => {
                    const stls = [];
                    document.querySelectorAll('link[rel="stylesheet"]').forEach(l => {
                        stls.push({ href: l.href, media: l.media || 'all' });
                    });
                    return stls;
                }""")

                # Scripts
                scripts = await page.evaluate("""() => {
                    const scrs = [];
                    document.querySelectorAll('script[src]').forEach(s => {
                        scrs.push({ src: s.src, async: s.async, defer: s.defer });
                    });
                    return scrs;
                }""")

                # Assets discovery
                assets = {
                    fonts: await page.evaluate("""() => {
                        const fnts = [];
                        document.querySelectorAll('link[href*="font"]').forEach(l => {
                            fnts.push(l.href);
                        });
                        return fnts;
                    """),
                    icons: await page.evaluate("""() => {
                        const icns = [];
                        document.querySelectorAll('link[rel*="icon"]').forEach(l => {
                            icns.push(l.href);
                        });
                        return icns;
                    """)}

                await browser.close()

                return SiteContent(
                    url=url,
                    title=title,
                    description=description,
                    html=html,
                    text=text,
                    sections=sections,
                    images=images,
                    videos=videos,
                    links=links,
                    styles=styles,
                    scripts=scripts,
                    metadata=metadata,
                    assets=assets
                )

            except Exception as e:
                await browser.close()
                raise Exception(f"Playwright extraction failed: {e}")

    async def _extract_with_fallback(self, url: str) -> SiteContent:
        """Fallback extraction without Playwright."""

        if not AIOHTTP_AVAILABLE:
            raise Exception("Neither Playwright nor aiohttp available. Install: pip install playwright aiohttp")

        from bs4 import BeautifulSoup

        async with aiohttp.ClientSession() as session:
            headers = {"User-Agent": self.user_agent}
            async with session.get(url, headers=headers) as resp:
                html = await resp.text()

        soup = BeautifulSoup(html, 'html.parser')

        title = soup.find('title')
        title = title.text if title else ""

        desc = soup.find('meta', attrs={'name': 'description'})
        description = desc.get('content', '') if desc else ""

        # Metadata
        metadata = {}
        for meta in soup.find_all('meta'):
            name = meta.get('name') or meta.get('property')
            content = meta.get('content')
            if name and content:
                metadata[name] = content

        # Text
        text = soup.get_text()

        # Images
        images = []
        for img in soup.find_all('img'):
            images.append({
                "src": img.get('src', ''),
                "alt": img.get('alt', ''),
                "width": img.get('width', ''),
                "height": img.get('height', '')
            })

        # Links
        links = []
        for a in soup.find_all('a', href=True):
            links.append({
                "href": a['href'],
                "text": a.get_text().strip(),
                "title": a.get('title', '')
            })

        # Sections
        sections = []
        for h in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            sections.append({
                "tag": h.name,
                "text": h.get_text().strip(),
                "level": int(h.name[1])
            })

        return SiteContent(
            url=url,
            title=title,
            description=description,
            html=html,
            text=text,
            sections=sections,
            images=images,
            videos=[],
            links=links,
            styles=[],
            scripts=[],
            metadata=metadata
        )


class AssetDownloader:
    """Downloads all assets from a site."""

    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Create subdirectories
        (self.output_dir / "images").mkdir(exist_ok=True)
        (self.output_dir / "videos").mkdir(exist_ok=True)
        (self.output_dir / "fonts").mkdir(exist_ok=True)
        (self.output_dir / "icons").mkdir(exist_ok=True)

    async def download_assets(self, content: SiteContent) -> Dict[str, List[str]]:
        """
        Download all assets from site content.

        Returns:
            Dict mapping asset type to list of local paths
        """
        downloaded = {
            "images": [],
            "videos": [],
            "fonts": [],
            "icons": []
        }

        # Download images
        for img in content.images:
            if img.get("src"):
                local_path = await self._download_file(img["src"], "images")
                if local_path:
                    downloaded["images"].append(local_path)

        # Download other assets
        for font_url in content.assets.get("fonts", []):
            local_path = await self._download_file(font_url, "fonts")
            if local_path:
                downloaded["fonts"].append(local_path)

        for icon_url in content.assets.get("icons", []):
            local_path = await self._download_file(icon_url, "icons")
            if local_path:
                downloaded["icons"].append(local_path)

        return downloaded

    async def _download_file(self, url: str, subdir: str) -> Optional[str]:
        """Download a single file."""
        try:
            if not AIOHTTP_AVAILABLE:
                return None

            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=30)) as resp:
                    if resp.status == 200:
                        # Generate filename
                        ext = os.path.splitext(urlparse(url).path)[1] or ".bin"
                        filename = hashlib.md5(url.encode()).hexdigest() + ext
                        local_path = self.output_dir / subdir / filename

                        # Save file
                        content = await resp.read()
                        local_path.write_bytes(content)

                        return str(local_path)
        except:
            return None


# Singleton
_extractor: Optional[ContentExtractor] = None

def get_extractor() -> ContentExtractor:
    """Get singleton extractor."""
    global _extractor
    if _extractor is None:
        _extractor = ContentExtractor()
    return _extractor


async def extract_site(url: str) -> SiteContent:
    """
    Convenience function to extract site content.

    Usage:
        content = await extract_site("https://example.com")
        print(content.title)
        print(len(content.images))
    """
    extractor = get_extractor()
    return await extractor.extract_site(url)
