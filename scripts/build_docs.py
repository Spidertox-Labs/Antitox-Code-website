#!/usr/bin/env python3
"""Generate static SEO-optimized HTML docs, search-index.json, and sitemap.xml for AntiTox Code website.

Stdlib-only (no pip packages required).
Reads user guides from ../Antitox-Code/user_docs (read-only) and technical guides from the website root.
"""

from __future__ import annotations

import html
import json
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple

SITE_URL = "https://antitox-code.pages.dev"
REPO_WEB = "https://github.com/Spidertox-Labs/Antitox-Code-website"
REPO_APP = "https://github.com/Spidertox-Labs/Antitox-Code"
TODAY = "2026-12-31"
CHECKED_VERSION = "v2.0.18"

WEB_ROOT = Path(__file__).resolve().parent.parent
APP_DOCS = WEB_ROOT.parent / "Antitox-Code" / "user_docs"
DOCS_OUT = WEB_ROOT / "docs"

# Ordered navigation groups: (section_label, [(slug, source_kind, filename, title, description, keywords)])
# source_kind: "app" -> ../Antitox-Code/user_docs/<filename>, "web" -> ./<filename>
DOC_GROUPS: List[Tuple[str, List[Tuple[str, str, str, str, str, str]]]] = [
    (
        "Getting Started",
        [
            (
                "getting-started",
                "app",
                "01-getting-started-and-onboarding.md",
                "Getting Started & First Launch",
                "Install AntiTox Code on Android, grant permissions, pick AI coding agents, set up the native Linux environment, and start coding without root.",
                "AntiTox Code setup, install Android IDE, Claude Code Android setup, Termux Linux onboarding",
            ),
            (
                "chat-and-conversations",
                "app",
                "02-chat-and-ai-conversations.md",
                "Chat & AI Conversations",
                "Use native AI chat in AntiTox Code: history drawer, attachments, voice input, tool approval cards, diffs, and slash commands.",
                "AntiTox Code chat, AI coding chat Android, slash commands, tool approvals",
            ),
            (
                "agents-and-models",
                "app",
                "03-agents-and-models.md",
                "AI Agents & Models",
                "Configure Antigravity (agy), Claude Code, OpenCode, Codex, DeepSeek Harness (dsh), and ACP agents with custom providers and live plan quotas.",
                "Claude Code Android, OpenCode Android, Codex Android, Antigravity agy, DeepSeek Harness dsh, AI agents",
            ),
            (
                "faq-and-glossary",
                "app",
                "15-faq-and-glossary.md",
                "FAQ & Glossary",
                "Answers to common questions about AntiTox Code, package ai.intelli, root access, privacy, and plain-English definitions of IDE and MCP terms.",
                "AntiTox Code FAQ, ai.intelli glossary, Android coding FAQ",
            ),
        ],
    ),
    (
        "Workspace & Coding",
        [
            (
                "projects-and-ide",
                "app",
                "04-projects-and-ide.md",
                "Projects & Code Editor (IDE)",
                "Edit code in multi-tab syntax-highlighted buffers, browse project files, inspect Git diffs, run builds, and read Go bridge daemon logs on Android.",
                "Android code editor, mobile IDE, Git diff Android, multi-tab editor",
            ),
            (
                "terminal-and-shell",
                "app",
                "05-terminal-and-shell.md",
                "Terminal & Linux Shell",
                "Run a full native-speed Linux shell on Android with pkg, apt, tmux sessions, virtual extra keys, pinch zoom, and Termux compatibility — no proot or root.",
                "Android Linux terminal, Termux native shell, pkg apt Android, SSH terminal Android",
            ),
            (
                "browser-and-web-preview",
                "app",
                "06-browser-and-web-preview.md",
                "Built-in Browser & Web Preview",
                "Preview localhost apps inside AntiTox Code with DevTools, desktop mode, tabs, CDP automation, and AI-controlled Browser MCP.",
                "Android localhost preview, Browser MCP, DevTools Android, mobile web preview",
            ),
            (
                "files-and-notes",
                "app",
                "07-files-and-notes.md",
                "Files & Notes",
                "Browse and manage phone project files and keep markdown notes and to-do lists synced with your AI coding agents.",
                "Android file explorer coding, markdown notes Android, agent notes MCP",
            ),
            (
                "github-integration",
                "app",
                "08-github-integration.md",
                "GitHub Integration",
                "Sign in with GitHub device flow, configure Git commit identity, clone repositories, publish projects, and manage branches directly on Android.",
                "GitHub Android app coding, git clone Android, GitHub device flow mobile",
            ),
            (
                "android-development",
                "app",
                "17-android-development.md",
                "Building Android Apps on the Phone",
                "Install Kotlin/Jetpack Compose, Flutter, and React Native toolchains in Ubuntu chroot and build APKs directly on ARM64 Android devices.",
                "build Android apps on phone, Kotlin Compose ARM64, Flutter Android phone build, React Native phone",
            ),
            (
                "mini-apps",
                "app",
                "18-mini-apps.md",
                "Mini Apps (.agapp) Builder",
                "Build, run, sign, install, and share sandboxed Mini Apps (.agapp) inside AntiTox Code with AI agents, permission prompts, and developer key backups.",
                "AntiTox Code Mini Apps, agapp, build phone mini apps AI",
            ),
        ],
    ),
    (
        "Automation & Tools",
        [
            (
                "mcp-servers-and-tools",
                "app",
                "09-mcp-servers-and-tools.md",
                "MCP Servers & Tools",
                "Enable 10 built-in MCP servers (Browser, Terminal, Android Automation, Edith, Notes, REA, Stitch, Themes) and install custom MCP servers.",
                "MCP servers Android, Model Context Protocol mobile, Browser MCP, Android Automation MCP",
            ),
            (
                "plugins-and-skills",
                "app",
                "10-plugins-and-skills.md",
                "Skills, Plugins & Slash Commands",
                "Extend AI coding agents with reusable skills, official plugins, custom AntiTox Code JS plugins, and custom slash commands.",
                "AI agent skills, AntiTox Code plugins, custom slash commands, Chrome extension host",
            ),
            (
                "edith-voice-assistant",
                "app",
                "11-edith-voice-assistant.md",
                "Edith Voice Assistant (Overview)",
                "Overview of Edith hands-free voice assistant, floating orb, background tasks, and all 10 Edith settings pages in AntiTox Code.",
                "Edith voice assistant, hands-free AI coding Android, voice approvals",
            ),
            (
                "reverse-engineering-rea",
                "app",
                "16-reverse-engineering-rea.md",
                "Reverse Engineering with REA",
                "Set up REA in Ubuntu chroot to inspect APKs, Flutter, React Native, and native binaries with AI agents and tool-group controls.",
                "REA reverse engineering MCP, APK analysis Android AI, Flutter reverse engineering",
            ),
            (
                "server-mode-and-remote-access",
                "app",
                "12-server-mode-and-remote-access.md",
                "Server Mode & Remote Access",
                "Run agy_ide_bridge and heavy builds on a VPS or home Linux box with SSH tunnels, saved profiles, port forwards, and token security.",
                "AntiTox Code server mode, remote VPS coding Android, SSH tunnel mobile IDE",
            ),
        ],
    ),
    (
        "Deep Technical Guides",
        [
            (
                "edith",
                "web",
                "edith.md",
                "Edith Voice Assistant (Full Guide)",
                "Deep dive into Edith wake phrases, background task delegation, spoken tool-approval policies, TTS/STT setup, and privacy notes.",
                "Edith full guide, wake phrases Android, spoken approvals AI agent",
            ),
            (
                "chroot",
                "web",
                "chroot.md",
                "Ubuntu Chroot Environment",
                "Run real Ubuntu 22.04/24.04/26.04 with glibc and apt on rooted Android phones using Magisk, KernelSU, or APatch alongside built-in Linux.",
                "Ubuntu chroot Android, rooted Android glibc apt, Magisk KernelSU Ubuntu IDE",
            ),
            (
                "remote-server",
                "web",
                "remote-server.md",
                "Running AntiTox Code on a Server (VPS)",
                "Complete guide and security checklist for deploying AntiTox Code's Go bridge on a remote Linux server or VPS over SSH.",
                "VPS AI coding server, agy_ide_bridge server setup, remote server security checklist",
            ),
            (
                "connect-to-pc-protocol",
                "web",
                "connect-to-pc-protocol.md",
                "Connect to PC Pairing Protocol",
                "Technical spec for mDNS discovery, 6-digit SPAKE2 zero-knowledge pairing, and scoped SSH keys linking AntiTox Code Android and VS Code.",
                "SPAKE2 pairing protocol, Connect to PC VS Code, mDNS scoped SSH keys",
            ),
        ],
    ),
    (
        "Reference",
        [
            (
                "settings-reference",
                "app",
                "13-settings-reference.md",
                "Complete Settings Reference",
                "Every settings screen and option in AntiTox Code documented in order: Themes, Agents, MCP, Terminal, Edith, ADB Connect, X11, and REA.",
                "AntiTox Code settings reference, Android IDE configuration, ADB Connect settings",
            ),
            (
                "troubleshooting-and-diagnostics",
                "app",
                "14-troubleshooting-and-diagnostics.md",
                "Troubleshooting & Diagnostics",
                "Fix connection, agent generation, terminal, Edith voice, and APK update issues using AntiTox Code's built-in diagnostics.",
                "AntiTox Code troubleshooting, Android IDE error fix, bridge diagnostics",
            ),
            (
                "feature-coverage",
                "app",
                "00-feature-coverage.md",
                "Feature Coverage Matrix",
                "Mapping of AntiTox Code user documentation chapters to real Kotlin UI screens, Settings sections, and Edith configuration pages.",
                "AntiTox Code feature matrix, Android IDE documentation coverage",
            ),
        ],
    ),
]

# Build quick lookup maps
FILE_TO_SLUG: Dict[str, str] = {}
ALL_PAGES: List[Dict[str, str]] = []
for section, items in DOC_GROUPS:
    for slug, kind, fname, title, desc, kw in items:
        FILE_TO_SLUG[fname] = slug
        FILE_TO_SLUG[fname.replace(".md", "")] = slug
        ALL_PAGES.append(
            {
                "slug": slug,
                "section": section,
                "kind": kind,
                "file": fname,
                "title": title,
                "description": desc,
                "keywords": kw,
            }
        )
FILE_TO_SLUG["README.md"] = ""
FILE_TO_SLUG["index.md"] = ""


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def slugify(text: str) -> str:
    s = re.sub(r"[`*_~<>]", "", text).lower()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    s = re.sub(r"\s+", "-", s.strip())
    s = re.sub(r"-+", "-", s)
    return s or "section"


def normalize_brand_prose(text: str) -> str:
    """Replace standalone prose 'Intelli' with 'AntiTox Code' while protecting code, paths, URLs & 'Intelli AI'/'Intelli Space'."""
    tokens: List[str] = []

    def stash(m: re.Match[str]) -> str:
        idx = len(tokens)
        tokens.append(m.group(0))
        return f"\x00T{idx}\x00"

    # Protect fenced code blocks, inline code, and markdown link destinations
    protected = re.sub(r"```[\s\S]*?```", stash, text)
    protected = re.sub(r"`[^`\n]+`", stash, protected)
    protected = re.sub(r"\]\(([^)]+)\)", stash, protected)
    protected = re.sub(r"https?://\S+", stash, protected)
    # Protect specific identifiers and historical names
    protected = re.sub(r"\bIntelli\s+AI\b", stash, protected)
    protected = re.sub(r"\bIntelli\s+Space\b", stash, protected)
    protected = re.sub(r"\bIntelli(?:BeforeSend|Application|Theme)\b", stash, protected)
    protected = re.sub(r"\bIntelli-v[\w.]*", stash, protected)
    protected = re.sub(r"(?<![A-Za-z0-9._/\-])Intelli(?![A-Za-z0-9._\-])", "AntiTox Code", protected)

    # Restore tokens in reverse order (in case nested)
    for i in range(len(tokens) - 1, -1, -1):
        protected = protected.replace(f"\x00T{i}\x00", tokens[i])
    return protected


def rewrite_href(raw: str, current_slug: str, source_kind: str, filename: str) -> Tuple[str, bool]:
    href = raw.strip()
    if not href:
        return "#", False
    if href.startswith("#"):
        return href, False
    if re.match(r"^(https?://|mailto:)", href, re.I):
        return href, True

    # Strip anchor and optional ./ or docs/ prefix
    if "#" in href:
        path_part, anchor = href.split("#", 1)
        anchor = "#" + anchor
    else:
        path_part, anchor = href, ""

    base_name = os.path.basename(path_part.rstrip("/"))
    if base_name in FILE_TO_SLUG:
        target_slug = FILE_TO_SLUG[base_name]
        if current_slug == "":
            return (f"{target_slug}/{anchor}" if target_slug else f"./{anchor}"), False
        if not target_slug:
            return f"../{anchor}", False
        return f"../{target_slug}/{anchor}", False

    # Fallback to GitHub source link
    repo = REPO_APP if source_kind == "app" else REPO_WEB
    subdir = "user_docs/" if source_kind == "app" else ""
    if path_part.endswith(".md"):
        return f"{repo}/blob/main/{subdir}{os.path.basename(path_part)}{anchor}", True
    return f"{repo}/blob/main/{subdir}{filename}", True


def inline_md(raw: str, current_slug: str, source_kind: str, filename: str) -> str:
    codes: List[str] = []

    def hold_code(m: re.Match[str]) -> str:
        idx = len(codes)
        codes.append(f"<code>{esc(m.group(1))}</code>")
        return f"\x00C{idx}\x00"

    work = re.sub(r"`([^`]+)`", hold_code, raw)
    # Remove inline raw HTML tags safely by escaping
    s = esc(work)

    # Links [label](url)
    def repl_link(m: re.Match[str]) -> str:
        label = m.group(1)
        raw_url = html.unescape(m.group(2))
        url, is_ext = rewrite_href(raw_url, current_slug, source_kind, filename)
        ext = ' target="_blank" rel="noopener noreferrer"' if is_ext else ""
        return f'<a href="{esc(url)}"{ext}>{label}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)

    return re.sub(r"\x00C(\d+)\x00", lambda m: codes[int(m.group(1))], s)


def parse_table_row(line: str) -> List[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [c.strip() for c in stripped.split("|")]


def markdown_to_html(md_text: str, current_slug: str, source_kind: str, filename: str) -> Tuple[str, List[Tuple[str, str]], str, str]:
    """Return (html_body, toc_list, first_h1_text, plain_text_excerpt)."""
    lines = md_text.replace("\r\n", "\n").split("\n")
    out: List[str] = []
    toc: List[Tuple[str, str]] = []
    used_ids: Dict[str, int] = {}
    first_h1 = ""
    i = 0

    def unique_id(title_text: str) -> str:
        base_id = slugify(title_text)
        n = used_ids.get(base_id, 0)
        used_ids[base_id] = n + 1
        return base_id if n == 0 else f"{base_id}-{n + 1}"

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip() or "text"
            code_lines: List[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            code_html = esc("\n".join(code_lines))
            out.append(
                f'<div class="docs-code-block">'
                f'<div class="docs-code-head"><span>{esc(lang)}</span>'
                f'<button type="button" class="docs-copy-code">Copy</button></div>'
                f'<pre><code>{code_html}</code></pre></div>'
            )
            continue

        # ATX Heading
        hm = re.match(r"^(#{1,4})\s+(.*)$", line)
        if hm:
            level = len(hm.group(1))
            raw_title = hm.group(2).strip()
            clean_plain = re.sub(r"[`*_~]", "", raw_title).strip()
            hid = unique_id(clean_plain)
            if level == 1 and not first_h1:
                first_h1 = clean_plain
                out.append(f'<h1 id="{esc(hid)}">{inline_md(raw_title, current_slug, source_kind, filename)}</h1>')
            else:
                # Enforce single h1 per page: demote any extra h1 to h2
                tag_level = 2 if level == 1 else level
                if tag_level == 2 and not re.match(r"^(contents|table of contents)$", clean_plain, re.I):
                    toc.append((hid, clean_plain))
                anchor = f'<a class="docs-anchor" href="#{esc(hid)}" aria-label="Link to {esc(clean_plain)}">#</a>'
                out.append(
                    f'<h{tag_level} id="{esc(hid)}">{inline_md(raw_title, current_slug, source_kind, filename)}{anchor}</h{tag_level}>'
                )
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^(?:---+|\*\*\*+)\s*$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq: List[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                bq.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            out.append(f'<blockquote><p>{inline_md(" ".join(bq), current_slug, source_kind, filename)}</p></blockquote>')
            continue

        # GFM Table
        if "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]):
            headers = parse_table_row(line)
            i += 2
            rows: List[List[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(parse_table_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{inline_md(h, current_slug, source_kind, filename)}</th>" for h in headers)
            tbody_parts: List[str] = []
            for row in rows:
                tds = "".join(
                    f"<td>{inline_md(row[idx] if idx < len(row) else '', current_slug, source_kind, filename)}</td>"
                    for idx in range(len(headers))
                )
                tbody_parts.append(f"<tr>{tds}</tr>")
            out.append(f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead><tbody>{"".join(tbody_parts)}</tbody></table></div>')
            continue

        # Lists (handles single-level nesting cleanly)
        lm = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", line)
        if lm:
            def consume_list(start_idx: int, base_indent: int) -> Tuple[str, int]:
                first = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", lines[start_idx])
                ordered = bool(first and first.group(2).endswith("."))
                tag = "ol" if ordered else "ul"
                items_html: List[str] = []
                j = start_idx
                while j < len(lines):
                    cur = lines[j]
                    if not cur.strip():
                        break
                    m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", cur)
                    if not m:
                        break
                    ind = len(m.group(1))
                    if ind < base_indent:
                        break
                    if ind > base_indent:
                        if items_html:
                            sub_html, j = consume_list(j, ind)
                            items_html[-1] = items_html[-1][:-5] + sub_html + "</li>"
                            continue
                        break
                    cur_ord = m.group(2).endswith(".")
                    if cur_ord != ordered:
                        break
                    txt = m.group(3).strip()
                    j += 1
                    while j < len(lines):
                        nxt = lines[j]
                        if not nxt.strip():
                            break
                        if re.match(r"^(\s*)([-*]|\d+\.)\s+", nxt):
                            break
                        if re.match(r"^(#{1,4}\s|```|>|\|)", nxt.strip()):
                            break
                        txt += " " + nxt.strip()
                        j += 1
                    items_html.append(f"<li>{inline_md(txt, current_slug, source_kind, filename)}</li>")
                return f"<{tag}>{''.join(items_html)}</{tag}>", j

            list_html, i = consume_list(i, len(lm.group(1)))
            out.append(list_html)
            continue

        if not stripped:
            i += 1
            continue

        # Paragraph
        para: List[str] = []
        while i < len(lines):
            cur = lines[i]
            cs = cur.strip()
            if not cs:
                break
            if re.match(r"^(#{1,4}\s|```|>|---+|\*\*\*+|\s*[-*]\s+|\s*\d+\.\s+|\|)", cur):
                break
            para.append(cs)
            i += 1
        out.append(f'<p>{inline_md(" ".join(para), current_slug, source_kind, filename)}</p>')

    body_html = "\n".join(out)
    plain = re.sub(r"<[^>]+>", " ", body_html)
    plain = html.unescape(re.sub(r"\s+", " ", plain)).strip()
    return body_html, toc, first_h1, plain


def build_sidebar_html(active_slug: str, depth_prefix: str) -> str:
    parts = [
        '<div class="docs-sidebar-head"><span>Documentation</span>'
        '<button type="button" class="docs-icon-btn" id="docsSidebarClose" aria-label="Close docs menu">&times;</button></div>'
    ]
    overview_cls = ' class="active"' if active_slug == "" else ""
    parts.append(
        '<div class="docs-nav-group">'
        '<div class="docs-nav-label">Start</div>'
        f'<ul class="docs-nav-list"><li><a href="{depth_prefix}"{overview_cls}>Overview &amp; Search</a></li></ul>'
        "</div>"
    )
    for section, items in DOC_GROUPS:
        lis = []
        for slug, _kind, _fn, title, _desc, _kw in items:
            cls = ' class="active"' if slug == active_slug else ""
            lis.append(f'<li><a href="{depth_prefix}{slug}/"{cls}>{esc(title)}</a></li>')
        parts.append(
            f'<div class="docs-nav-group">'
            f'<div class="docs-nav-label">{esc(section)}</div>'
            f'<ul class="docs-nav-list">{"".join(lis)}</ul></div>'
        )
    return "\n".join(parts)


DATE_PUBLISHED = "2026-12-28"
NOINDEX_SLUGS = {"feature-coverage"}
CROSSLINK_CALLOUTS: Dict[str, str] = {
    "edith-voice-assistant": (
        '<blockquote class="docs-crosslink"><p><strong>Guide scope:</strong> This page is the <em>Settings &amp; UI Overview</em> '
        'for Edith (all 10 configuration screens). For wake phrases, spoken approvals, background delegation, TTS/STT setup, and privacy details, '
        'read the <a href="../edith/">Edith Voice Assistant (Full Guide) &rarr;</a>.</p></blockquote>'
    ),
    "edith": (
        '<blockquote class="docs-crosslink"><p><strong>Guide scope:</strong> This is the <em>Full Deep-Dive Guide</em> for Edith. '
        'For a quick map of every toggle and configuration screen in the app, see the '
        '<a href="../edith-voice-assistant/">Edith Voice Assistant (Settings &amp; UI Overview) &rarr;</a>.</p></blockquote>'
    ),
    "server-mode-and-remote-access": (
        '<blockquote class="docs-crosslink"><p><strong>Guide scope:</strong> This page is the <em>App Settings Overview</em> '
        'for switching between phone, server, and SSH tunnel modes. For step-by-step VPS provisioning, reverse proxy setup, and the security checklist, '
        'read <a href="../remote-server/">Running AntiTox Code on a Server (VPS Guide) &rarr;</a>.</p></blockquote>'
    ),
    "remote-server": (
        '<blockquote class="docs-crosslink"><p><strong>Guide scope:</strong> This is the complete <em>VPS Setup &amp; Security Guide</em> '
        'for hosting <code>agy_ide_bridge</code> on a remote Linux server. For a concise tour of the in-app connection settings, see '
        '<a href="../server-mode-and-remote-access/">Server Mode &amp; Remote Access (App Settings Overview) &rarr;</a>.</p></blockquote>'
    ),
}


def render_page(
    *,
    slug: str,
    title: str,
    doc_section: str,
    description: str,
    keywords: str,
    article_html: str,
    toc: List[Tuple[str, str]],
    source_url: str,
    prev_page: Dict[str, str] | None,
    next_page: Dict[str, str] | None,
    read_minutes: int,
    is_hub: bool = False,
) -> str:
    root_rel = ".." if is_hub else "../.."
    docs_rel = "." if is_hub else ".."
    docs_href_prefix = "./" if is_hub else "../"
    canonical = f"{SITE_URL}/docs/" if is_hub else f"{SITE_URL}/docs/{slug}/"
    page_title = "AntiTox Code Documentation — Guides, Agents, Terminal & MCP" if is_hub else f"{title} — AntiTox Code Docs"
    robots_content = (
        "noindex, follow"
        if slug in NOINDEX_SLUGS
        else "index, follow, max-image-preview:large, max-snippet:-1"
    )

    breadcrumb_items = [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
        {"@type": "ListItem", "position": 2, "name": "Docs", "item": f"{SITE_URL}/docs/"},
    ]
    if not is_hub:
        breadcrumb_items.append({"@type": "ListItem", "position": 3, "name": title, "item": canonical})

    main_entity: Dict[str, object] = {
        "@type": "CollectionPage" if is_hub else "TechArticle",
        "headline": title,
        "name": page_title,
        "description": description,
        "url": canonical,
        "mainEntityOfPage": canonical,
        "inLanguage": "en",
        "datePublished": DATE_PUBLISHED,
        "dateModified": TODAY,
        "image": f"{SITE_URL}/readme/og-image.png",
        "isPartOf": {"@type": "WebSite", "name": "AntiTox Code", "url": f"{SITE_URL}/"},
        "author": {"@type": "Organization", "name": "SpiderTox Labs", "url": "https://spidertox-labs.pages.dev/"},
        "publisher": {
            "@type": "Organization",
            "name": "SpiderTox Labs",
            "url": "https://spidertox-labs.pages.dev/",
            "logo": {
                "@type": "ImageObject",
                "url": f"{SITE_URL}/readme/icon-512.png",
            },
        },
    }
    if is_hub:
        main_entity["hasPart"] = [
            {
                "@type": "TechArticle",
                "name": p["title"],
                "url": f"{SITE_URL}/docs/{p['slug']}/",
            }
            for p in ALL_PAGES
            if p["slug"] not in NOINDEX_SLUGS
        ]

    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            main_entity,
            {
                "@type": "BreadcrumbList",
                "itemListElement": breadcrumb_items,
            },
        ],
    }

    sidebar_html = build_sidebar_html(slug, docs_href_prefix)
    toc_links = "".join(f'<li><a href="#{esc(hid)}">{esc(htxt)}</a></li>' for hid, htxt in toc[:24])
    mobile_toc_html = (
        f'<details class="docs-toc-mobile"><summary>On this page</summary><ul>{toc_links}</ul></details>'
        if toc_links
        else ""
    )
    desktop_toc_html = (
        f'<aside class="docs-toc" aria-label="On this page"><div class="docs-toc-label">On this page</div><ul id="docsTocList">{toc_links}</ul></aside>'
        if toc_links
        else '<aside class="docs-toc" aria-hidden="true"></aside>'
    )

    pager_html = ""
    if prev_page or next_page:
        prev_card = (
            f'<a class="docs-pager-card" href="{docs_href_prefix}{prev_page["slug"]}/">'
            f'<span class="docs-pager-kicker">&larr; Previous</span>'
            f'<span class="docs-pager-title">{esc(prev_page["title"])}</span></a>'
            if prev_page
            else "<div></div>"
        )
        next_card = (
            f'<a class="docs-pager-card next" href="{docs_href_prefix}{next_page["slug"]}/">'
            f'<span class="docs-pager-kicker">Next &rarr;</span>'
            f'<span class="docs-pager-title">{esc(next_page["title"])}</span></a>'
            if next_page
            else ""
        )
        pager_html = f'<nav class="docs-pager" aria-label="Documentation pagination">{prev_card}{next_card}</nav>'

    crumb_tail = "" if is_hub else f' <span aria-hidden="true">/</span> <span>{esc(title)}</span>'
    meta_row = (
        f'<div class="docs-meta-row">'
        f'<span>Checked with AntiTox Code {CHECKED_VERSION}</span>'
        f'<span aria-hidden="true">&middot;</span>'
        f'<span>{read_minutes} min read</span>'
        f'<span aria-hidden="true">&middot;</span>'
        f'<a href="{esc(source_url)}" target="_blank" rel="noopener noreferrer">View Markdown source &nearr;</a>'
        f'</div>'
    )

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light" data-docs-base="{docs_rel}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="keywords" content="{esc(keywords)}">
  <meta name="author" content="KRISHNA (spidertox)">
  <meta name="robots" content="{robots_content}">
  <meta name="theme-color" content="#FEF1CF">
  <link rel="canonical" href="{esc(canonical)}">

  <meta property="og:type" content="{'website' if is_hub else 'article'}">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:site_name" content="AntiTox Code by SpiderTox Labs">
  <meta property="og:title" content="{esc(page_title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{SITE_URL}/readme/og-image.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:alt" content="AntiTox Code Documentation — Android AI Coding IDE">
  <meta property="og:locale" content="en_US">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(page_title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{SITE_URL}/readme/og-image.png">
  <meta name="twitter:image:alt" content="AntiTox Code Documentation — Android AI Coding IDE">

  <script type="application/ld+json">
{json.dumps(json_ld, indent=2, ensure_ascii=False)}
  </script>

  <link rel="icon" href="{root_rel}/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="{root_rel}/readme/icon-32.png">
  <link rel="apple-touch-icon" sizes="180x180" href="{root_rel}/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <script>
    (function () {{
      try {{
        var saved = localStorage.getItem('intelli-theme');
        if (saved === 'dark' || saved === 'light') {{
          document.documentElement.setAttribute('data-theme', saved);
        }}
      }} catch (e) {{}}
    }})();
  </script>
  <link rel="stylesheet" href="{root_rel}/style.css">
  <link rel="stylesheet" href="{docs_rel}/docs.css">
</head>
<body class="docs-body">
  <div class="docs-ambient" aria-hidden="true"></div>

  <header class="docs-header">
    <div class="docs-header-inner">
      <a href="{docs_href_prefix}" class="docs-brand">
        <img src="{root_rel}/readme/icon.svg" alt="AntiTox Code logo" width="28" height="28" decoding="async">
        <span>AntiTox Code</span>
        <span class="docs-badge">Docs</span>
      </a>

      <div class="docs-header-actions">
        <button type="button" class="docs-search-trigger" data-open-docs-search aria-label="Search documentation">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <span class="docs-search-label">Search docs</span>
          <kbd>Ctrl K</kbd>
        </button>
        <button type="button" class="docs-icon-btn" id="docsThemeBtn" aria-label="Toggle Paper or Midnight theme" title="Toggle theme">
          <svg id="docsIconSun" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" style="display:none"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>
          <svg id="docsIconMoon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>
        </button>
        <a href="{REPO_APP}" target="_blank" rel="noopener noreferrer" class="docs-icon-btn" aria-label="AntiTox Code on GitHub" title="GitHub">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z"/></svg>
        </a>
        <a href="/" class="docs-home-link">Main Site</a>
      </div>
    </div>
  </header>

  <div class="docs-mobile-subbar">
    <button type="button" class="docs-menu-btn" id="docsMenuBtn" aria-controls="docsSidebar" aria-expanded="false">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><line x1="9" y1="4" x2="9" y2="20"/></svg>
      <span>Menu</span>
    </button>
    <span class="docs-mobile-current">{esc(title)}</span>
  </div>

  <div class="docs-backdrop" id="docsBackdrop"></div>

  <div class="docs-shell">
    <aside class="docs-sidebar" id="docsSidebar" aria-label="Documentation navigation">
      {sidebar_html}
    </aside>

    <main class="docs-main">
      <nav class="docs-breadcrumb" aria-label="Breadcrumb">
        <a href="/">Home</a>
        <span aria-hidden="true">/</span>
        <a href="{docs_href_prefix}">Docs</a>{crumb_tail}
      </nav>
      <div class="docs-section-kicker">{esc(doc_section)}</div>
      <article class="docs-article">
        {article_html if is_hub else ""}
        {"" if is_hub else meta_row + CROSSLINK_CALLOUTS.get(slug, "") + mobile_toc_html + article_html}
      </article>
      {pager_html}
    </main>

    {desktop_toc_html}
  </div>

  <footer class="docs-footer">
    <div class="docs-footer-inner">
      <span>&copy; 2026–2027 AntiTox Code (formerly Intelli AI) &middot; Package <code>ai.intelli</code> &middot; GNU GPLv3</span>
      <span><a href="/">Home</a> &middot; <a href="/promo">Promo</a> &middot; <a href="/privacy">Privacy</a> &middot; <a href="{REPO_APP}/releases" target="_blank" rel="noopener noreferrer">Releases</a></span>
    </div>
  </footer>

  <div class="docs-search-modal" id="docsSearchModal" role="dialog" aria-modal="true" aria-label="Search documentation" hidden>
    <div class="docs-search-dialog">
      <div class="docs-search-input-wrap">
        <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
        <input type="search" id="docsSearchInput" placeholder="Search guides, agents, MCP, terminal, Edith…" autocomplete="off">
        <button type="button" class="docs-icon-btn" id="docsSearchClose" aria-label="Close search">&times;</button>
      </div>
      <div class="docs-search-results" id="docsSearchResults"></div>
    </div>
  </div>

  <script src="{docs_rel}/docs.js" defer></script>
</body>
</html>
"""


def build_hub_article() -> str:
    sections_html: List[str] = [
        "<h1>AntiTox Code Documentation</h1>",
        "<p>Official user guides and technical specs for <strong>AntiTox Code</strong> (formerly Intelli AI, package <code>ai.intelli</code>): "
        "run Antigravity (<code>agy</code>), Claude Code, OpenCode, Codex, DeepSeek Harness (<code>dsh</code>), and ACP agents with a "
        "native-speed Linux shell, multi-tab code editor, and 10 built-in MCP servers on Android.</p>",
        '<button type="button" class="docs-hub-search" data-open-docs-search>'
        '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>'
        '<span>Search all 23 guides &amp; technical specs&hellip; (or press <code>/</code>)</span></button>',
        '<div class="table-wrap"><table><thead><tr><th>I want to&hellip;</th><th>Open guide</th></tr></thead><tbody>'
        '<tr><td>Set up AntiTox Code for the first time</td><td><a href="getting-started/">Getting Started &amp; First Launch</a></td></tr>'
        '<tr><td>Configure Claude Code, Codex, OpenCode, agy or DeepSeek Harness</td><td><a href="agents-and-models/">AI Agents &amp; Models</a></td></tr>'
        '<tr><td>Use the Linux terminal (<code>pkg</code>/<code>apt</code>, no root)</td><td><a href="terminal-and-shell/">Terminal &amp; Linux Shell</a></td></tr>'
        '<tr><td>Enable Browser, Terminal, Android or REA MCP servers</td><td><a href="mcp-servers-and-tools/">MCP Servers &amp; Tools</a></td></tr>'
        '<tr><td>Set up Edith hands-free voice assistant</td><td><a href="edith/">Edith Voice Assistant (Full Guide)</a></td></tr>'
        '<tr><td>Run real Ubuntu on a rooted phone</td><td><a href="chroot/">Ubuntu Chroot Environment</a></td></tr>'
        '<tr><td>Host agents on a VPS or connect to VS Code</td><td><a href="remote-server/">Server Mode (VPS)</a> &middot; <a href="connect-to-pc-protocol/">Connect to PC</a></td></tr>'
        '<tr><td>Fix a broken setup or read diagnostics</td><td><a href="troubleshooting-and-diagnostics/">Troubleshooting &amp; Diagnostics</a></td></tr>'
        "</tbody></table></div>",
    ]

    for section, items in DOC_GROUPS:
        sid = slugify(section)
        cards = "".join(
            f'<a class="docs-hub-card" href="{slug}/"><strong>{esc(title)}</strong><span>{esc(desc)}</span></a>'
            for slug, _k, _f, title, desc, _kw in items
        )
        sections_html.append(f'<h2 id="{sid}">{esc(section)}</h2><div class="docs-hub-grid">{cards}</div>')

    return "\n".join(sections_html)


def write_sitemap(pages: List[Dict[str, str]]) -> None:
    urls = [
        (f"{SITE_URL}/", TODAY, "weekly", "1.0"),
        (f"{SITE_URL}/docs/", TODAY, "weekly", "0.9"),
    ]
    for p in pages:
        if p["slug"] in NOINDEX_SLUGS:
            continue
        prio = "0.8" if p["section"] in ("Getting Started", "Workspace & Coding", "Deep Technical Guides") else "0.7"
        urls.append((f"{SITE_URL}/docs/{p['slug']}/", TODAY, "monthly", prio))
    urls.extend(
        [
            (f"{SITE_URL}/promo", TODAY, "monthly", "0.8"),
            (f"{SITE_URL}/privacy", TODAY, "monthly", "0.6"),
        ]
    )
    entries = "\n".join(
        f"  <url>\n    <loc>{esc(loc)}</loc>\n    <lastmod>{lm}</lastmod>\n"
        f"    <changefreq>{cf}</changefreq>\n    <priority>{pr}</priority>\n  </url>"
        for loc, lm, cf, pr in urls
    )
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{entries}\n</urlset>\n'
    (WEB_ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    return len(urls)


def main() -> None:
    DOCS_OUT.mkdir(parents=True, exist_ok=True)
    search_index: List[Dict[str, object]] = []

    # Generate docs hub (/docs/index.html)
    hub_toc = [(slugify(s), s) for s, _ in DOC_GROUPS]
    hub_html = render_page(
        slug="",
        title="AntiTox Code Documentation",
        doc_section="Documentation Hub",
        description="Official AntiTox Code docs: setup guides for Android AI coding agents, native Linux terminal, Browser MCP, Edith voice, Ubuntu chroot, and VPS setups.",
        keywords="AntiTox Code docs, Android AI IDE documentation, Claude Code Android guide, Termux Linux guide, MCP servers Android, Edith voice assistant",
        article_html=build_hub_article(),
        toc=hub_toc,
        source_url=f"{REPO_APP}/tree/main/user_docs",
        prev_page=None,
        next_page=ALL_PAGES[0],
        read_minutes=2,
        is_hub=True,
    )
    (DOCS_OUT / "index.html").write_text(hub_html, encoding="utf-8")

    # Generate each doc page
    for i, page in enumerate(ALL_PAGES):
        src_path = (APP_DOCS / page["file"]) if page["kind"] == "app" else (WEB_ROOT / page["file"])
        if not src_path.exists():
            raise FileNotFoundError(f"Missing doc source: {src_path}")
        raw_md = src_path.read_text(encoding="utf-8")
        normalized = normalize_brand_prose(raw_md)
        body_html, toc, _h1, plain = markdown_to_html(normalized, page["slug"], page["kind"], page["file"])
        words = len(plain.split())
        read_minutes = max(1, round(words / 220))
        source_url = (
            f"{REPO_APP}/blob/main/user_docs/{page['file']}"
            if page["kind"] == "app"
            else f"{REPO_WEB}/blob/main/{page['file']}"
        )

        # Avoid duplicate h1 if markdown starts without one
        if not re.search(r"<h1\b", body_html):
            body_html = f"<h1>{esc(page['title'])}</h1>\n{body_html}"

        out_dir = DOCS_OUT / page["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        html_doc = render_page(
            slug=page["slug"],
            title=page["title"],
            doc_section=page["section"],
            description=page["description"],
            keywords=page["keywords"],
            article_html=body_html,
            toc=toc,
            source_url=source_url,
            prev_page=ALL_PAGES[i - 1] if i > 0 else None,
            next_page=ALL_PAGES[i + 1] if i + 1 < len(ALL_PAGES) else None,
            read_minutes=read_minutes,
        )
        (out_dir / "index.html").write_text(html_doc, encoding="utf-8")

        search_index.append(
            {
                "slug": page["slug"],
                "title": page["title"],
                "section": page["section"],
                "description": page["description"],
                "headings": [h for _id, h in toc[:20]],
                "excerpt": plain[:600],
            }
        )

    (DOCS_OUT / "search-index.json").write_text(
        json.dumps(search_index, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    sitemap_count = write_sitemap(ALL_PAGES)
    print(f"Generated docs hub + {len(ALL_PAGES)} static doc pages, search-index.json, and sitemap.xml ({sitemap_count} URLs).")


if __name__ == "__main__":
    main()
