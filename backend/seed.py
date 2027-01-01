from config import SUPERADMIN_PASSWORD
from db.database import SessionLocal
from db import models
from migrate import init_db
from passlib.context import CryptContext
import hashlib
import os

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

def seed():
    # Ensure tables + new columns exist before any query (seed.py runs
    # standalone in the container CMD, before uvicorn imports main.py).
    init_db()
    db = SessionLocal()
    try:
        # Basic Configuration - use env var or default
        DOMAIN = os.getenv("DOMAIN", "ai.alshawwaf.ca")

        # Seed Superadmin
        admin_email = os.getenv("SUPERADMIN_EMAIL", f"admin@{DOMAIN}")
        admin_password = SUPERADMIN_PASSWORD

        user = db.query(models.User).filter(models.User.email == admin_email).first()
        if not user:
            print(f"Seeding superadmin user: {admin_email}")
            new_user = models.User(
                email=admin_email,
                hashed_password=get_password_hash(admin_password),
                is_admin=True
            )
            db.add(new_user)
            db.commit()
            print("Superadmin seeded successfully.")
        else:
            print("Superadmin already exists.")

        # Seed the MCP bootstrap API key from the environment so /api/mcp accepts
        # `Authorization: Bearer $DEVHUB_MCP_TOKEN` on a fresh deploy without an
        # admin minting a key by hand (the n8n DevHub agent's bearer credential is
        # provisioned from the same env var). No-op when the var is absent, which
        # preserves the manual-key behavior. Idempotent (keyed on the sha256 hash)
        # and the raw token is never printed.
        mcp_token = (os.getenv("DEVHUB_MCP_TOKEN") or "").strip()
        if mcp_token:
            key_hash = hashlib.sha256(mcp_token.encode("utf-8")).hexdigest()
            existing_key = db.query(models.ApiKey).filter(
                models.ApiKey.key_hash == key_hash
            ).first()
            owner = db.query(models.User).filter(models.User.email == admin_email).first()
            if existing_key:
                print("MCP bootstrap API key already present.")
            elif owner is None:
                print("WARNING: cannot seed MCP API key — admin user missing.")
            else:
                db.add(models.ApiKey(
                    owner_id=owner.id,
                    name="MCP bootstrap key",
                    prefix=mcp_token[:12],
                    key_hash=key_hash,
                    scopes=["read", "write"],
                    revoked=False,
                ))
                db.commit()
                print("Seeded MCP bootstrap API key from DEVHUB_MCP_TOKEN.")

        # Name-consistency migration: converge existing board rows onto the
        # canonical display names (idempotent — only renames when the old name
        # exists and the new one doesn't, so it never clobbers or duplicates).
        # It runs BEFORE the sync below: the sync adds every app whose name is
        # missing, so an old name left in place would get a second tile.
        renames = [
            ("SAML IDP Simulator", "Identity Provider (IdP)"),
            ("IDP Simulator", "Identity Provider (IdP)"),
            ("KhalIDP", "Identity Provider (IdP)"),
            ("Policy Pilot", "PolicyPilot"),
            ("Demo Server", "Threat Prevention Server"),
            ("CP Demo Server", "Threat Prevention Server"),
            ("CP Script Builder", "Script Builder"),
            ("Docs-to-Swagger", "Docs to Swagger"),
        ]
        renamed = 0
        for old, new in renames:
            old_row = db.query(models.Application).filter(models.Application.name == old).first()
            new_row = db.query(models.Application).filter(models.Application.name == new).first()
            if old_row and not new_row:
                old_row.name = new
                renamed += 1
        if renamed:
            db.commit()
            print(f"Name-consistency migration renamed {renamed} app(s).")

        # Seed/upsert applications — adds any missing by name,
        # leaves existing rows untouched so admin edits survive redeploys.
        print("Syncing applications...")
        apps = [
                models.Application(
                    name="AI Guardrails Playground",
                    description="AI security guardrails",
                    url=f"https://guardrails.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/ai-guardrails-demo",
                    category="AI Security",
                    icon="/logos/ai-guardrails.svg",
                    is_live=True
                ),
                models.Application(
                    name="Training Portal",
                    description="AI development training platform",
                    url=f"https://training.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/training-portal",
                    category="Training",
                    icon="/logos/training.png",
                    is_live=True
                ),
                models.Application(
                    name="Docs to Swagger",
                    description="Convert API docs to OpenAPI",
                    url=f"https://swagger.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/cp-docs-to-swagger",
                    category="Developer Tools",
                    icon="/logos/docs-to-swagger.svg",
                    is_live=True
                ),
                models.Application(
                    name="n8n Workflow",
                    description="AI workflow automation platform",
                    url=f"https://n8n.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/cp-agentic-mcp-playground",
                    category="Automation",
                    icon="/logos/n8n.png",
                    is_live=True
                ),
                models.Application(
                    name="Open WebUI",
                    description="Chat interface for AI models",
                    url=f"https://chat.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/cp-agentic-mcp-playground",
                    category="AI Chat",
                    icon="/logos/openwebui.png",
                    is_live=True
                ),
                models.Application(
                    name="Flowise",
                    description="Visual LLM flow builder",
                    url=f"https://flowise.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/cp-agentic-mcp-playground",
                    category="AI Development",
                    icon="/logos/flowise.png",
                    is_live=True
                ),
                models.Application(
                    name="Langflow",
                    description="Visual AI pipeline designer",
                    url=f"https://langflow.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/cp-agentic-mcp-playground",
                    category="AI Development",
                    icon="/logos/langflow.png",
                    is_live=True
                ),
                models.Application(
                    name="OpenClaw",
                    description="Personal AI assistant gateway",
                    url=f"https://claw.{DOMAIN}",
                    github_url="https://github.com/openclaw",
                    category="Agentic AI",
                    icon="/logos/openclaw.png",
                    is_live=True
                ),
                models.Application(
                    name="AI Basic Training",
                    description="AI/ML learning curriculum: Classic ML, Neural Networks, Generative AI",
                    url=f"https://learn.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/ai-basic-training",
                    category="Training",
                    icon="/logos/ai-basic-training.svg",
                    is_live=True
                ),
                models.Application(
                    name="Drawbridge",
                    description="Integration server — connectors & simulators for lab integrations",
                    url=f"https://dcsim.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/Drawbridge",
                    category="Integration",
                    icon="/logos/drawbridge.svg",
                    is_live=True
                ),
                models.Application(
                    name="Identity Provider (IdP)",
                    description="Full Identity Provider simulator — SAML SSO, SCIM provisioning, security POCs",
                    url=f"https://idp.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/SAML_IDP_Simulator",
                    category="Security Demo",
                    icon="/logos/identity-provider.svg",
                    is_live=True
                ),
                models.Application(
                    name="Threat Prevention Server",
                    description="Threat prevention demo - test IPS, malware emulation, and network security controls",
                    url=f"https://threat.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/cp_demo_server",
                    category="Security Demo",
                    icon="/logos/threat-prevention.svg",
                    is_live=True
                ),
                models.Application(
                    name="Script Builder",
                    description="Firewall deployment script generator",
                    url=f"https://scriptbuilder.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/cp-script-builder",
                    category="Developer Tools",
                    icon="/logos/script-builder.svg",
                    is_live=True
                ),
                models.Application(
                    name="PolicyPilot",
                    description="Access automation — turns a ticket into the right Check Point policy change (split out of Drawbridge)",
                    url=f"https://policypilot.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/PolicyPilot",
                    category="Automation",
                    icon="/logos/policypilot.svg",
                    is_live=True
                ),
                # Services of the lab host that had no tile.
                models.Application(
                    name="Langfuse",
                    description="Traces, latency and cost of every model call the lab agents make",
                    url=f"https://trace.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/cp-agentic-mcp-playground",
                    category="Observability",
                    icon="/logos/langfuse.svg",
                    is_live=True
                ),
                models.Application(
                    name="AI-Infra-Guard",
                    description="AI red teaming: scans models, agents and MCP servers for weaknesses",
                    url=f"https://aig.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/cp-agentic-mcp-playground",
                    category="AI Security",
                    icon="/logos/ai-infra-guard.svg",
                    is_live=True
                ),
                models.Application(
                    name="Dokploy",
                    description="Deploys, updates and routes every app on this host",
                    url=f"https://dokploy.{DOMAIN}",
                    github_url="https://github.com/alshawwaf/ubuntu-dokploy-ai",
                    category="Infrastructure",
                    icon="/logos/dokploy.svg",
                    is_live=True
                ),
                # Pages under pages.<domain>. embeddable is set here rather than in
                # embed_direct below, so an admin who turns it off keeps it off.
                models.Application(
                    name="Narrated Video Builder",
                    description="Turns a slide deck and a script into a narrated video",
                    url=f"https://pages.{DOMAIN}/narrated-video-builder/",
                    category="Developer Tools",
                    icon="/logos/narrated-video-builder.svg",
                    is_live=True,
                    embeddable=True
                ),
                models.Application(
                    name="Claude Code Agent",
                    description="Claude Code rebuilt as n8n, Flowise and Langflow agents",
                    url=f"https://pages.{DOMAIN}/claude-code-agent/",
                    category="Agentic AI",
                    icon="/logos/claude-code-agent.svg",
                    is_live=True,
                    embeddable=True
                ),
                models.Application(
                    name="Gaia OS in SmartConsole",
                    description="Configures Gaia OS on many gateways from SmartConsole through Ansible",
                    url=f"https://pages.{DOMAIN}/gaia-os-in-smartconsole/",
                    category="Automation",
                    icon="/logos/gaia-os.svg",
                    is_live=True,
                    embeddable=True
                ),
        ]
        added = 0
        for app in apps:
            existing = db.query(models.Application).filter(
                models.Application.name == app.name
            ).first()
            if not existing:
                db.add(app)
                added += 1
        db.commit()
        print(f"Application sync complete. Added {added} new app(s).")

        # Icons of the in-house apps. An icon is set only when it is empty or still one of the
        # earlier defaults listed here, so an icon an admin chose is never reverted on redeploy.
        own_icons = {
            "AI Guardrails Playground": ("/logos/ai-guardrails.svg", {"/logos/guardrails.png", "lucide:ShieldCheck"}),
            "Docs to Swagger": ("/logos/docs-to-swagger.svg", {"/logos/swagger.png"}),
            "AI Basic Training": ("/logos/ai-basic-training.svg", {"/logos/ai-basic-training.png", "lucide:Sparkles"}),
            "Drawbridge": ("/logos/drawbridge.svg", {"lucide:Cable"}),
            "Identity Provider (IdP)": ("/logos/identity-provider.svg", {"lucide:KeyRound"}),
            "Threat Prevention Server": ("/logos/threat-prevention.svg", {"lucide:Server"}),
            "Script Builder": ("/logos/script-builder.svg", {"lucide:Terminal"}),
            "PolicyPilot": ("/logos/policypilot.svg", {"lucide:Compass"}),
            "Narrated Video Builder": ("/logos/narrated-video-builder.svg", {"lucide:Clapperboard"}),
            "Claude Code Agent": ("/logos/claude-code-agent.svg", {"lucide:Bot"}),
            "Gaia OS in SmartConsole": ("/logos/gaia-os.svg", {"lucide:SlidersHorizontal"}),
            "Training Portal": ("lucide:GraduationCap", set()),
        }
        changed = 0
        for app_name, (new_icon, earlier) in own_icons.items():
            row = db.query(models.Application).filter(
                models.Application.name == app_name
            ).first()
            if row and (not row.icon or row.icon in earlier):
                row.icon = new_icon
                changed += 1
        if changed:
            db.commit()
            print(f"Icon update complete. Updated {changed} app icon(s).")

        # Run every app inside a window. Each app gets its recommended method:
        # framable apps (and root-only SPAs / token dashboards) render the real URL
        # directly; the same-origin proxy is reserved for simple apps that block
        # framing but tolerate a path prefix. Only apps NOT yet configured for
        # embedding are touched here, so admin toggles stand.
        # Every app frames its REAL URL directly. The same-origin path-prefix proxy
        # is retired: it can't survive login redirects / SPA routing / non-GET methods
        # (it surfaced raw "405 Not Allowed" from the upstream nginx). Direct embed +
        # an edge frame-ancestors allowance (a Traefik hubframe middleware on each
        # app's route, or one default middleware on the entrypoint) is the reliable
        # path for ALL apps.
        embed_direct = {
            "Docs to Swagger", "Open WebUI", "Flowise",
            "Training Portal", "Identity Provider (IdP)", "AI Guardrails Playground",
            "n8n Workflow", "Langflow", "OpenClaw",
            "AI Basic Training", "Threat Prevention Server", "Script Builder",
            "Drawbridge", "PolicyPilot",
        }
        embed_proxy = set()  # retired — see note above
        changed_embed = 0
        for a in db.query(models.Application).all():
            if a.embeddable or a.proxy_embed:
                continue  # already set up to embed — don't override
            if a.name in embed_direct:
                a.embeddable = True
                changed_embed += 1
            elif a.name in embed_proxy:
                a.proxy_embed = True
                changed_embed += 1
        if changed_embed:
            db.commit()
            print(f"Embed config applied to {changed_embed} app(s).")

        # Correction for earlier installs that routed these through the proxy:
        # n8n / Langflow are root-only SPAs and OpenClaw is a token-gated dashboard,
        # none of which the path-prefix proxy can serve. Force them to direct embed
        # even if a prior deploy set proxy_embed.
        force_direct = {"n8n Workflow", "Langflow", "OpenClaw"}
        fixed = 0
        for a in db.query(models.Application).all():
            if a.name in force_direct and (not a.embeddable or a.proxy_embed):
                a.embeddable = True
                a.proxy_embed = False
                fixed += 1
        if fixed:
            db.commit()
            print(f"Direct-embed correction applied to {fixed} app(s).")

        # URL correction: n8n is served at n8n.<domain> (the canonical host — requires its route + valid
        # cert configured in Dokploy). Migrate any row still holding the old workflow.<domain> value back to
        # n8n.<domain>. Only touches the row if it still holds that old value, so an admin-set URL is preserved.
        url_fixes = {"n8n Workflow": (f"https://workflow.{DOMAIN}", f"https://n8n.{DOMAIN}")}
        url_fixed = 0
        for name, (old_url, new_url) in url_fixes.items():
            row = db.query(models.Application).filter(models.Application.name == name).first()
            if row and row.url == old_url:
                row.url = new_url
                url_fixed += 1
        if url_fixed:
            db.commit()
            print(f"URL correction applied to {url_fixed} app(s).")

        # Retire the path-prefix proxy for EVERY app (incl. ones renamed by an admin,
        # e.g. "Demo Server" -> "Threat Prevention Server"): flip any proxy_embed row
        # to direct embed. The proxy 405s on login/SPA flows; direct embed lets the
        # probe show a clean status and, with an edge frame-ancestors allowance, the
        # app renders in-window.
        proxy_retired = 0
        for a in db.query(models.Application).all():
            if a.proxy_embed:
                a.proxy_embed = False
                a.embeddable = True
                proxy_retired += 1
        if proxy_retired:
            db.commit()
            print(f"Retired proxy embedding for {proxy_retired} app(s) -> direct.")

        # One-shot correction: a prior deploy briefly forced Open WebUI to
        # open-in-new-tab (its socket.io reads a localStorage token, which looked
        # frame-blocked). hub.<domain> and chat.<domain> are SAME-SITE, so the
        # frame shares chat's storage — once the user has signed in to chat, the
        # embedded window streams fine. Flip it back to direct embed.
        owui = db.query(models.Application).filter(models.Application.name == "Open WebUI").first()
        if owui and not owui.embeddable:
            owui.embeddable = True
            owui.proxy_embed = False
            db.commit()
            print("Open WebUI restored to direct embed (same-site frame shares its storage).")

    finally:
        db.close()

if __name__ == "__main__":
    seed()
