"""initial schema

Revision ID: 8b8d5377e2d3
Revises:
Create Date: 2026-03-11 18:40:06.383380
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '8b8d5377e2d3'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('username', sa.String(255), unique=True, nullable=False),
        sa.Column('email', sa.String(255), unique=True, nullable=False),
        sa.Column('display_name', sa.String(255)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'engines',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(255), unique=True, nullable=False),
        sa.Column('description', sa.Text()),
        sa.Column('supported_formats', sa.JSON(), server_default='[]'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        'repositories',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(255), unique=True, nullable=False),
        sa.Column('url', sa.String(500)),
        sa.Column('engine_id', sa.Integer(), sa.ForeignKey('engines.id')),
        sa.Column('default_branch', sa.String(100), server_default='main'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    release_type = sa.Enum('sprint', 'hot_fix', name='releasetype')
    release_status = sa.Enum('draft', 'pending_publish', 'published', 'failed', name='releasestatus')

    op.create_table(
        'releases',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('version', sa.String(50), nullable=False),
        sa.Column('release_type', release_type, nullable=False),
        sa.Column('status', release_status, nullable=False, server_default='draft'),
        sa.Column('engine_id', sa.Integer(), sa.ForeignKey('engines.id')),
        sa.Column('repository_id', sa.Integer(), sa.ForeignKey('repositories.id')),
        sa.Column('created_by', sa.String(255), nullable=False),
        sa.Column('description', sa.Text()),
        sa.Column('package_metadata', sa.JSON(), server_default='{}'),
        sa.Column('suggested_commit_message', sa.Text()),
        sa.Column('git_instructions', sa.Text()),
        sa.Column('ai_summary', sa.Text()),
        sa.Column('jira_epic_key', sa.String(50)),
        sa.Column('jira_epic_url', sa.String(500)),
        sa.Column('jira_epic_title', sa.String(500)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index('ix_releases_status', 'releases', ['status'])
    op.create_index('ix_releases_created_at', 'releases', ['created_at'])
    op.create_index('ix_releases_engine_status', 'releases', ['engine_id', 'status'])

    rule_format = sa.Enum('json', 'yara', 'sigma', name='ruleformat')

    op.create_table(
        'release_items',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('release_id', sa.Integer(), sa.ForeignKey('releases.id', ondelete='CASCADE'), nullable=False),
        sa.Column('rule_name', sa.String(500), nullable=False),
        sa.Column('rule_format', rule_format, nullable=False),
        sa.Column('file_path', sa.String(1000)),
        sa.Column('content_hash', sa.String(64)),
        sa.Column('change_type', sa.String(20)),
        sa.Column('selected', sa.Boolean(), server_default='true'),
        sa.Column('rule_metadata', sa.JSON(), server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index('ix_release_items_release_id', 'release_items', ['release_id'])
    op.create_index('ix_release_items_rule_name', 'release_items', ['rule_name'])

    op.create_table(
        'publish_confirmations',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('release_id', sa.Integer(), sa.ForeignKey('releases.id', ondelete='CASCADE'), unique=True, nullable=False),
        sa.Column('commit_hash', sa.String(64), nullable=False),
        sa.Column('confirmed_by', sa.String(255), nullable=False),
        sa.Column('verified', sa.Boolean(), server_default='false'),
        sa.Column('verification_details', sa.JSON(), server_default='{}'),
        sa.Column('confirmed_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.CheckConstraint("length(commit_hash) >= 7", name='ck_commit_hash_min_length'),
    )
    op.create_index('ix_publish_confirmations_commit_hash', 'publish_confirmations', ['commit_hash'])

    op.create_table(
        'audit_logs',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('action', sa.String(100), nullable=False),
        sa.Column('entity_type', sa.String(50)),
        sa.Column('entity_id', sa.Integer()),
        sa.Column('actor', sa.String(255)),
        sa.Column('details', sa.JSON(), server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index('ix_audit_logs_created_at', 'audit_logs', ['created_at'])
    op.create_index('ix_audit_logs_entity', 'audit_logs', ['entity_type', 'entity_id'])
    op.create_index('ix_audit_logs_action', 'audit_logs', ['action'])


def downgrade() -> None:
    op.drop_table('audit_logs')
    op.drop_table('publish_confirmations')
    op.drop_table('release_items')
    op.drop_table('releases')
    op.drop_table('repositories')
    op.drop_table('engines')
    op.drop_table('users')
    sa.Enum(name='releasetype').drop(op.get_bind())
    sa.Enum(name='releasestatus').drop(op.get_bind())
    sa.Enum(name='ruleformat').drop(op.get_bind())
