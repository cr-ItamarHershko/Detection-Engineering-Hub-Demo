"""
POC seed script — creates tables and populates demo data.

Usage: DATABASE_URL=sqlite:///./poc.db python seed.py
"""

import os
os.environ.setdefault("DATABASE_URL", "sqlite:///./poc.db")

from datetime import datetime, timedelta

from app.core.database import Base, engine, SessionLocal
from app.models.models import (
    User, UserRole, Engine, Repository, Release, ReleaseItem,
    ReleaseType, ReleaseStatus, RuleFormat, PublishConfirmation, AuditLog,
)
from app.services.auth import hash_password

def seed():
    # Create all tables
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Skip if already seeded
    if db.query(User).first():
        print("Database already seeded. Delete poc.db to re-seed.")
        db.close()
        return

    print("Creating tables and seeding demo data...")

    # --- Demo users ---
    admin = User(
        username="admin", email="admin@detection-hub.local",
        display_name="Admin User", password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
    )
    researcher = User(
        username="researcher", email="researcher@detection-hub.local",
        display_name="Jane Doe (Researcher)", password_hash=hash_password("researcher123"),
        role=UserRole.RESEARCHER,
    )
    viewer = User(
        username="viewer", email="viewer@detection-hub.local",
        display_name="View-Only User", password_hash=hash_password("viewer123"),
        role=UserRole.VIEWER,
    )
    tam_user = User(
        username="tam_user", email="tam@detection-hub.local",
        display_name="TAM User", password_hash=hash_password("tam123"),
        role=UserRole.TAM,
    )
    db.add_all([admin, researcher, viewer, tam_user])
    db.flush()

    # --- Engines ---
    bep = Engine(name="BEP", description="Behavioral Endpoint Protection", supported_formats=["sigma"])
    fileless = Engine(name="Fileless", description="Fileless detection engine", supported_formats=["yara", "dotnet"])
    vpp = Engine(name="VPP", description="Variant Payload Prevention", supported_formats=["yara", "boss"])
    vfp = Engine(name="VFP", description="Variant File Protection", supported_formats=["yara"])
    db.add_all([bep, fileless, vpp, vfp])
    db.flush()

    # --- Repositories ---
    repo_variant = Repository(name="Security-Content-Variant", url="https://github.com/cybereason-labs/Security-Content-Variant", engine_id=vfp.id)
    repo_pcp = Repository(name="Security-Content-PCP", url="https://github.com/cybereason-labs/Security-Content-PCP", engine_id=bep.id)
    repo_fileless = Repository(name="Security-Content-Fileless", url="https://github.com/cybereason-labs/Security-Content-Fileless", engine_id=fileless.id)
    db.add_all([repo_variant, repo_pcp, repo_fileless])
    db.flush()

    now = datetime.utcnow()

    # --- Published release (v1.0.0) ---
    r1 = Release(
        version="1.0.0", release_type=ReleaseType.SPRINT,
        status=ReleaseStatus.PUBLISHED, engine_id=bep.id,
        repository_id=repo_pcp.id, created_by="researcher",
        description="Initial detection rule package for BEP engine",
        package_metadata={
            "formats": ["json"],
            "diff": {"previous_version": None, "entries": [
                {"rule_name": "detect_powershell_download", "change_type": "added"},
                {"rule_name": "detect_mimikatz_usage", "change_type": "added"},
                {"rule_name": "detect_lateral_movement", "change_type": "added"},
                {"rule_name": "detect_dns_tunneling", "change_type": "added"},
                {"rule_name": "detect_credential_dump", "change_type": "added"},
            ], "summary": "First release: +5 rules"},
            "version_proposal": {"current_version": None, "proposed_version": "1.0.0"},
        },
        suggested_commit_message="[Detection] Sprint Release v1.0.0\n\n5 rules (+5 added, ~0 modified, -0 removed)\n\nInitial detection rule package for Splunk ES",
        git_instructions="# WARNING: The Detection Hub does NOT commit or push on your behalf.\n# Run these commands manually in your terminal:\n\ngit checkout main\ngit pull origin main\ngit add .\ngit commit -m \"[Detection] Sprint Release v1.0.0\"\ngit push origin main\ngit rev-parse HEAD  # Copy this hash for confirmation",
        ai_summary="## Release v1.0.0 — Sprint Release\n\n**Status:** Published\n**Rules:** 5 total (+5 added)\n**Format:** JSON\n\nInitial detection package covering PowerShell downloads, Mimikatz usage, lateral movement, DNS tunneling, and credential dumping.",
        jira_epic_key="DET-101",
        jira_epic_url="https://your-org.atlassian.net/browse/DET-101",
        jira_epic_title="[Detection] Sprint Release v1.0.0",
        created_at=now - timedelta(days=30),
        updated_at=now - timedelta(days=30),
    )
    db.add(r1)
    db.flush()

    # Release items for v1.0.0
    rules_v1 = [
        ("detect_powershell_download", "Detects PowerShell download cradle patterns"),
        ("detect_mimikatz_usage", "Detects Mimikatz credential harvesting"),
        ("detect_lateral_movement", "Detects lateral movement via PsExec/WMI"),
        ("detect_dns_tunneling", "Detects DNS tunneling via high-entropy queries"),
        ("detect_credential_dump", "Detects LSASS credential dumping"),
    ]
    for i, (name, desc) in enumerate(rules_v1):
        db.add(ReleaseItem(
            release_id=r1.id, rule_name=name, rule_format=RuleFormat.JSON,
            file_path=f"rules/{name}.json", content_hash=f"aaa{i:04d}bbbbcccc",
            change_type="added", selected=True, rule_metadata={"description": desc, "severity": "high"},
        ))

    # Publish confirmation for v1.0.0
    db.add(PublishConfirmation(
        release_id=r1.id, commit_hash="a1b2c3d4e5f6789012345678",
        confirmed_by="researcher", verified=True,
        verification_details={"method": "format_only"},
        confirmed_at=now - timedelta(days=30),
    ))

    # --- Published release (v1.1.0) ---
    r2 = Release(
        version="1.1.0", release_type=ReleaseType.SPRINT,
        status=ReleaseStatus.PUBLISHED, engine_id=bep.id,
        repository_id=repo_pcp.id, created_by="researcher",
        description="Added ransomware and C2 detection rules",
        package_metadata={
            "formats": ["json"],
            "diff": {"previous_version": "1.0.0", "entries": [
                {"rule_name": "detect_ransomware_behavior", "change_type": "added"},
                {"rule_name": "detect_c2_beaconing", "change_type": "added"},
                {"rule_name": "detect_powershell_download", "change_type": "modified"},
            ], "summary": "v1.0.0 → v1.1.0: +2 added, ~1 modified"},
            "version_proposal": {"current_version": "1.0.0", "proposed_version": "1.1.0"},
        },
        suggested_commit_message="[Detection] Sprint Release v1.1.0\n\n7 rules (+2 added, ~1 modified, -0 removed)",
        git_instructions="# WARNING: The Detection Hub does NOT commit or push on your behalf.\n# Run these commands manually in your terminal:\n\ngit checkout main\ngit pull origin main\ngit add .\ngit commit -m \"[Detection] Sprint Release v1.1.0\"\ngit push origin main\ngit rev-parse HEAD",
        ai_summary="## Release v1.1.0 — Sprint Release\n\n**Status:** Published\n**Rules:** 7 total (+2 added, ~1 modified)\n\nAdded ransomware behavior and C2 beaconing detection. Updated PowerShell download rule with new indicators.",
        jira_epic_key="DET-115",
        jira_epic_url="https://your-org.atlassian.net/browse/DET-115",
        jira_epic_title="[Detection] Sprint Release v1.1.0",
        created_at=now - timedelta(days=14),
        updated_at=now - timedelta(days=14),
    )
    db.add(r2)
    db.flush()

    for i, (name, desc) in enumerate(rules_v1):
        db.add(ReleaseItem(
            release_id=r2.id, rule_name=name, rule_format=RuleFormat.JSON,
            file_path=f"rules/{name}.json",
            content_hash=f"aaa{i:04d}bbbbcccc" if name != "detect_powershell_download" else "bbb0000ccccdddd",
            change_type="modified" if name == "detect_powershell_download" else "unchanged",
            selected=True, rule_metadata={"description": desc, "severity": "high"},
        ))
    for i, (name, desc) in enumerate([
        ("detect_ransomware_behavior", "Detects ransomware file encryption patterns"),
        ("detect_c2_beaconing", "Detects periodic C2 callback beaconing"),
    ]):
        db.add(ReleaseItem(
            release_id=r2.id, rule_name=name, rule_format=RuleFormat.JSON,
            file_path=f"rules/{name}.json", content_hash=f"ccc{i:04d}ddddeeee",
            change_type="added", selected=True, rule_metadata={"description": desc, "severity": "critical"},
        ))

    db.add(PublishConfirmation(
        release_id=r2.id, commit_hash="f1e2d3c4b5a6789012345678",
        confirmed_by="researcher", verified=True,
        verification_details={"method": "format_only"},
        confirmed_at=now - timedelta(days=14),
    ))

    # --- Pending release (v1.1.1 hot fix) ---
    r3 = Release(
        version="1.1.1", release_type=ReleaseType.HOT_FIX,
        status=ReleaseStatus.PENDING_PUBLISH, engine_id=bep.id,
        repository_id=repo_pcp.id, created_by="researcher",
        description="Hot fix: false positive reduction in C2 beaconing rule",
        package_metadata={
            "formats": ["json"],
            "diff": {"previous_version": "1.1.0", "entries": [
                {"rule_name": "detect_c2_beaconing", "change_type": "modified"},
            ], "summary": "v1.1.0 → v1.1.1: ~1 modified (hot fix)"},
            "version_proposal": {"current_version": "1.1.0", "proposed_version": "1.1.1"},
        },
        suggested_commit_message="[Detection] Hot Fix v1.1.1\n\n7 rules (~1 modified)\n\nHot fix: false positive reduction in C2 beaconing rule",
        git_instructions="# WARNING: The Detection Hub does NOT commit or push on your behalf.\n# Run these commands manually in your terminal:\n\ngit checkout main\ngit pull origin main\ngit add .\ngit commit -m \"[Detection] Hot Fix v1.1.1\"\ngit push origin main\ngit rev-parse HEAD  # Copy this hash for confirmation",
        ai_summary="## Release v1.1.1 — Hot Fix\n\n**Status:** Awaiting Publish\n**Rules:** 7 total (~1 modified)\n\nFalse-positive reduction in the C2 beaconing detection rule. Tightened beacon interval thresholds.",
        created_at=now - timedelta(hours=3),
        updated_at=now - timedelta(hours=3),
    )
    db.add(r3)
    db.flush()

    # Items for pending release
    for i, (name, desc) in enumerate(rules_v1 + [
        ("detect_ransomware_behavior", "Detects ransomware file encryption patterns"),
        ("detect_c2_beaconing", "Detects periodic C2 callback beaconing (updated thresholds)"),
    ]):
        db.add(ReleaseItem(
            release_id=r3.id, rule_name=name, rule_format=RuleFormat.JSON,
            file_path=f"rules/{name}.json",
            content_hash=f"ddd{i:04d}eeeeffff" if name == "detect_c2_beaconing" else f"aaa{i:04d}bbbbcccc",
            change_type="modified" if name == "detect_c2_beaconing" else "unchanged",
            selected=True, rule_metadata={"description": desc},
        ))

    # --- Audit logs ---
    db.add(AuditLog(action="release_prepared", entity_type="release", entity_id=r1.id, actor="researcher",
                     details={"version": "1.0.0", "rule_count": 5}, created_at=now - timedelta(days=30)))
    db.add(AuditLog(action="publish_confirmed", entity_type="release", entity_id=r1.id, actor="researcher",
                     details={"commit_hash": "a1b2c3d4e5f6789012345678", "version": "1.0.0"}, created_at=now - timedelta(days=30)))
    db.add(AuditLog(action="release_prepared", entity_type="release", entity_id=r2.id, actor="researcher",
                     details={"version": "1.1.0", "rule_count": 7}, created_at=now - timedelta(days=14)))
    db.add(AuditLog(action="publish_confirmed", entity_type="release", entity_id=r2.id, actor="researcher",
                     details={"commit_hash": "f1e2d3c4b5a6789012345678", "version": "1.1.0"}, created_at=now - timedelta(days=14)))
    db.add(AuditLog(action="release_prepared", entity_type="release", entity_id=r3.id, actor="researcher",
                     details={"version": "1.1.1", "rule_count": 7}, created_at=now - timedelta(hours=3)))

    db.commit()
    db.close()
    print("Seeded successfully!")
    print()
    print("Demo users:")
    print("  admin      / admin123       (admin role)")
    print("  researcher / researcher123  (researcher role — can prepare/confirm)")
    print("  viewer     / viewer123      (viewer role — read only)")
    print("  tam_user   / tam123        (tam role)")


if __name__ == "__main__":
    seed()
