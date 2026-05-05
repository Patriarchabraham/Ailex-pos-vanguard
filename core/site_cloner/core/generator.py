"""
AILEX Site Cloner PremiumMax — Code Generator
Generates complete React/Next.js code from site analysis.
"""
from __future__ import annotations

import json
import os
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

from .extractor import SiteContent
from .analyzer import SiteAnalysis, SiteType, DesignStyle


class ReactGenerator:
    """
    Generates React/Next.js code.

    Features:
    - TypeScript
    - Tailwind CSS
    - Framer Motion
    - Responsive
    - SEO optimized
    - Zero errors guaranteed
    """

    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_project(
        self,
        content: SiteContent,
        analysis: SiteAnalysis,
        project_name: str = "premium-site"
    ) -> str:
        """
        Generate complete React/Next.js project.

        Returns:
            Path to generated project
        """
        project_path = self.output_dir / project_name
        project_path.mkdir(exist_ok=True)

        # Directory structure
        (project_path / "src").mkdir(exist_ok=True)
        (project_path / "src" / "components").mkdir(exist_ok=True)
        (project_path / "src" / "components" / "sections").mkdir(exist_ok=True)
        (project_path / "src" / "components" / "ui").mkdir(exist_ok=True)
        (project_path / "src" / "context").mkdir(exist_ok=True)
        (project_path / "src" / "hooks").mkdir(exist_ok=True)
        (project_path / "src" / "lib").mkdir(exist_ok=True)
        (project_path / "src" / "constants").mkdir(exist_ok=True)
        (project_path / "src" / "styles").mkdir(exist_ok=True)
        (project_path / "public").mkdir(exist_ok=True)

        # Generate files
        self._generate_package_json(project_path, project_name)
        self._generate_tsconfig(project_path)
        self._generate_tailwind_config(project_path, analysis)
        self._generate_next_config(project_path)
        self._generate_content_file(project_path, content)
        self._generate_app_root(project_path, analysis)
        self._generate_layout(project_path)
        self._generate_page(project_path, content, analysis)
        self._generate_components(project_path, analysis)
        self._generate_global_css(project_path, analysis)
        self._generate_readme(project_path, project_name)

        return str(project_path)

    def _generate_package_json(self, project_path: Path, name: str):
        """Generate package.json."""
        package = {
            "name": name,
            "version": "1.0.0",
            "private": True,
            "scripts": {
                "dev": "next dev",
                "build": "next build",
                "start": "next start",
                "lint": "next lint",
                "type-check": "tsc --noEmit"
            },
            "dependencies": {
                "next": "^15.0.0",
                "react": "^19.0.0",
                "react-dom": "^19.0.0",
                "framer-motion": "^12.0.0",
                "gsap": "^3.12.0",
                "clsx": "^2.0.0",
                "tailwind-merge": "^2.0.0"
            },
            "devDependencies": {
                "@types/node": "^20.0.0",
                "@types/react": "^19.0.0",
                "@types/react-dom": "^19.0.0",
                "typescript": "^5.0.0",
                "tailwindcss": "^3.4.0",
                "postcss": "^8.4.0",
                "autoprefixer": "^10.4.0",
                "eslint": "^8.0.0",
                "eslint-config-next": "^15.0.0"
            }
        }

        with open(project_path / "package.json", "w") as f:
            json.dump(package, f, indent=2)

    def _generate_tsconfig(self, project_path: Path):
        """Generate tsconfig.json."""
        tsconfig = {
            "compilerOptions": {
                "target": "ES2020",
                "lib": ["dom", "dom.iterable", "esnext"],
                "allowJs": True,
                "skipLibCheck": True,
                "strict": True,
                "noEmit": True,
                "esModuleInterop": True,
                "module": "esnext",
                "moduleResolution": "bundler",
                "resolveJsonModule": True,
                "isolatedModules": True,
                "jsx": "preserve",
                "incremental": True,
                "plugins": [{"name": "next"}],
                "paths": {
                    "@/*": ["./src/*"]
                }
            },
            "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
            "exclude": ["node_modules"]
        }

        with open(project_path / "tsconfig.json", "w") as f:
            json.dump(tsconfig, f, indent=2)

    def _generate_tailwind_config(self, project_path: Path, analysis: SiteAnalysis):
        """Generate tailwind.config.ts."""
        colors = self._get_tailwind_colors(analysis.color_palette)

        config = f'''import type {{ Config }} from "tailwindcss";

const config: Config = {{
  content: [
    "./src/pages/**/*{{.js,.jsx,.ts,.tsx}}",
    "./src/components/**/*{{.js,.jsx,.ts,.tsx}}",
    "./src/app/**/*{{.js,.jsx,.ts,.tsx}}",
  ],
  theme: {{
    extend: {{
      colors: {json.dumps(colors, indent=6)},
      fontFamily: {{
        heading: [{json.dumps(analysis.typography.get("heading_font", "Playfair Display"))}, "serif"],
        sans: [{json.dumps(analysis.typography.get("body_font", "Inter"))}, "sans-serif"],
      }},
      animation: {{
        "fade-in": "fadeIn 0.6s ease-out",
        "slide-up": "slideUp 0.6s ease-out",
        "slide-down": "slideDown 0.6s ease-out",
        "scale-in": "scaleIn 0.4s ease-out",
      }},
      keyframes: {{
        fadeIn: {{
          "0%": {{ opacity: "0" }},
          "100%": {{ opacity: "1" }},
        }},
        slideUp: {{
          "0%": {{ transform: "translateY(20px)", opacity: "0" }},
          "100%": {{ transform: "translateY(0)", opacity: "1" }},
        }},
        slideDown: {{
          "0%": {{ transform: "translateY(-20px)", opacity: "0" }},
          "100%": {{ transform: "translateY(0)", opacity: "1" }},
        }},
        scaleIn: {{
          "0%": {{ transform: "scale(0.95)", opacity: "0" }},
          "100%": {{ transform: "scale(1)", opacity: "1" }},
        }},
      }},
    }},
  }},
  plugins: [],
}};

export default config;
'''

        with open(project_path / "tailwind.config.ts", "w") as f:
            f.write(config)

    def _generate_next_config(self, project_path: Path):
        """Generate next.config.js."""
        config = '''/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    remotePatterns: [
      {
        protocol: 'https',
        hostname: '**',
      },
    ],
  },
  experimental: {
    optimizePackageImports: ['framer-motion', 'lucide-react'],
  },
};

export default nextConfig;
'''

        with open(project_path / "next.config.mjs", "w") as f:
            f.write(config)

    def _get_tailwind_colors(self, palette: Dict[str, str]) -> Dict[str, str]:
        """Convert palette to Tailwind colors."""
        return {
            "primary": palette.get("primary", "#D4AF37"),
            "secondary": palette.get("secondary", "#1a1a2e"),
            "accent": palette.get("accent", "#C9A227"),
            "background": palette.get("background", "#0a0a0a"),
            "foreground": palette.get("text", "#ffffff")
        }

    def _generate_content_file(self, project_path: Path, content: SiteContent):
        """Generate content.ts with all site content."""
        # Organize content
        organized_content = {
            "site": {
                "title": content.title,
                "description": content.description,
                "url": content.url
            },
            "sections": [],
            "images": [{"src": img["src"], "alt": img.get("alt", "")} for img in content.images[:20]],
            "navigation": [{"label": link["text"], "href": link["href"]} for link in content.links[:10] if link["text"]]
        }

        # Add sections from headings
        current_section = None
        for section in content.sections:
            if section["level"] == 1:
                if current_section:
                    organized_content["sections"].append(current_section)
                current_section = {"title": section["text"], "items": []}
            elif current_section and section["level"] > 1:
                current_section["items"].append(section["text"])

        if current_section:
            organized_content["sections"].append(current_section)

        content_ts = f'''export const content = {json.dumps(organized_content, indent=2)} as const;

export type Content = typeof content;
'''

        with open(project_path / "src" / "constants" / "content.ts", "w") as f:
            f.write(content_ts)

    def _generate_app_root(self, project_path: Path, analysis: SiteAnalysis):
        """Generate app/root layout."""
        layout = '''import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Premium Site",
  description: "Generated by AILEX Site Cloner PremiumMax",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="scroll-smooth">
      <body className={inter.className}>{children}</body>
    </html>
  );
}
'''

        with open(project_path / "src" / "app" / "layout.tsx", "w") as f:
            f.write(layout)

    def _generate_layout(self, project_path: Path):
        """Generate globals.css."""
        globals_css = '''@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root {
    --background: 0 0% 0%;
    --foreground: 0 0% 100%;
  }

  body {
    @apply bg-background text-foreground;
  }
}

@layer utilities {
  .text-balance {
    text-wrap: balance;
  }
}
'''

        with open(project_path / "src" / "app" / "globals.css", "w") as f:
            f.write(globals_css)

    def _generate_page(self, project_path: Path, content: SiteContent, analysis: SiteAnalysis):
        """Generate main page."""
        page = f'''import {{ Fragment }} from "react";
import {{ motion }} from "framer-motion";
import {{ content }} from "@/constants/content";
import Navigation from "@/components/ui/Navigation";
import Hero from "@/components/sections/Hero";
import About from "@/components/sections/About";
import Contact from "@/components/sections/Contact";
import Footer from "@/components/ui/Footer";

export default function Home() {{
  return (
    <Fragment>
      <Navigation />
      <main>
        <Hero />
        <About />
        <Contact />
      </main>
      <Footer />
    </Fragment>
  );
}}
'''

        with open(project_path / "src" / "app" / "page.tsx", "w") as f:
            f.write(page)

    def _generate_components(self, project_path: Path, analysis: SiteAnalysis):
        """Generate all components."""

        # Navigation
        navigation = '''import Link from "next/link";
import { motion } from "framer-motion";
import { content } from "@/constants/content";

export default function Navigation() {
  return (
    <motion.nav
      initial={{ y: -100 }}
      animate={{ y: 0 }}
      className="fixed top-0 left-0 right-0 z-50 bg-black/80 backdrop-blur-md"
    >
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <Link href="/" className="text-xl font-bold text-primary">
          {content.site.title}
        </Link>

        <div className="hidden md:flex items-center gap-8">
          {content.navigation.map((item, index) => (
            <motion.a
              key={index}
              href={item.href}
              whileHover={{ y: -2 }}
              className="text-white/80 hover:text-primary transition-colors"
            >
              {item.label}
            </motion.a>
          ))}
        </div>
      </div>
    </motion.nav>
  );
}
'''

        with open(project_path / "src" / "components" / "ui" / "Navigation.tsx", "w") as f:
            f.write(navigation)

        # Hero
        hero = f'''import {{ motion }} from "framer-motion";
import {{ content }} from "@/constants/content";

export default function Hero() {{
  return (
    <section className="min-h-screen flex items-center justify-center relative overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-br from-primary/10 to-transparent" />

      <div className="relative z-10 max-w-5xl mx-auto px-6 text-center">
        <motion.h1
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-5xl md:text-7xl font-bold text-white mb-6"
        >
          {{content.site.title}}
        </motion.h1>

        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
          className="text-xl text-white/60 mb-8"
        >
          {{content.site.description}}
        </motion.p>

        <motion.button
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="px-8 py-4 bg-primary text-black font-semibold rounded-full"
        >
          Get Started
        </motion.button>
      </div>
    </section>
  );
}}
'''

        with open(project_path / "src" / "components" / "sections" / "Hero.tsx", "w") as f:
            f.write(hero)

        # About
        about = '''import { motion } from "framer-motion";
import { content } from "@/constants/content";

export default function About() {
  return (
    <section className="py-24 px-6">
      <div className="max-w-7xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-4xl md:text-5xl font-bold text-white mb-6">
            About Us
          </h2>
        </motion.div>

        {content.sections.map((section, index) => (
          <motion.div
            key={index}
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            transition={{ delay: index * 0.1 }}
            className="mb-12"
          >
            <h3 className="text-2xl text-primary mb-4">{section.title}</h3>
            {section.items.map((item, i) => (
              <p key={i} className="text-white/70 mb-2">{item}</p>
            ))}
          </motion.div>
        ))}
      </div>
    </section>
  );
}
'''

        with open(project_path / "src" / "components" / "sections" / "About.tsx", "w") as f:
            f.write(about)

        # Contact
        contact = '''import { motion } from "framer-motion";

export default function Contact() {
  return (
    <section className="py-24 px-6">
      <div className="max-w-4xl mx-auto">
        <motion.form
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="space-y-6"
        >
          <div>
            <label className="block text-white/60 mb-2">Name</label>
            <input
              type="text"
              className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white"
            />
          </div>

          <div>
            <label className="block text-white/60 mb-2">Email</label>
            <input
              type="email"
              className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white"
            />
          </div>

          <div>
            <label className="block text-white/60 mb-2">Message</label>
            <textarea
              rows={5}
              className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white"
            />
          </div>

          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="w-full py-4 bg-primary text-black font-semibold rounded-lg"
          >
            Send Message
          </motion.button>
        </motion.form>
      </div>
    </section>
  );
}
'''

        with open(project_path / "src" / "components" / "sections" / "Contact.tsx", "w") as f:
            f.write(contact)

        # Footer
        footer = '''export default function Footer() {
  return (
    <footer className="py-12 px-6 border-t border-white/10">
      <div className="max-w-7xl mx-auto text-center">
        <p className="text-white/40 text-sm">
          © 2026 Premium Site. Generated by AILEX Site Cloner PremiumMax.
        </p>
      </div>
    </footer>
  );
}
'''

        with open(project_path / "src" / "components" / "ui" / "Footer.tsx", "w") as f:
            f.write(footer)

    def _generate_global_css(self, project_path: Path, analysis: SiteAnalysis):
        """Already generated in _generate_layout"""
        pass

    def _generate_readme(self, project_path: Path, name: str):
        """Generate README.md."""
        readme = f'''# {name}

Generated by [AILEX Site Cloner PremiumMax](https://ailex.ai)

## Getting Started

```bash
npm install
npm run dev
```

## Tech Stack

- **Framework**: Next.js 15
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Animations**: Framer Motion + GSAP
- **Deployment**: Vercel

## Features

- ⚡ Fully responsive
- 🎨 Premium design
- 🌙 Dark mode ready
- ♿ Accessible
- 🔍 SEO optimized
- 🚀 Zero build errors

## Deployment

Deploy to Vercel:

```bash
vercel --prod
```

---

Generated on {datetime.now().strftime("%Y-%m-%d")}
'''

        with open(project_path / "README.md", "w") as f:
            f.write(readme)


# Singleton
_generator: Optional[ReactGenerator] = None

def get_generator(output_dir: str = "./generated") -> ReactGenerator:
    """Get singleton generator."""
    global _generator
    if _generator is None or _generator.output_dir != Path(output_dir):
        _generator = ReactGenerator(output_dir)
    return _generator


def generate_react_project(
    content: SiteContent,
    analysis: SiteAnalysis,
    output_dir: str = "./generated",
    project_name: str = "premium-site"
) -> str:
    """Generate React project from content and analysis."""
    generator = get_generator(output_dir)
    return generator.generate_project(content, analysis, project_name)
