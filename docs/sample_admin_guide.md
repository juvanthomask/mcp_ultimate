# CloudSync Admin Guide

## Overview
CloudSync is a secure file sync platform for distributed teams. This admin guide
explains organization-level controls, audit settings, retention policy behavior,
and incident workflows for workspace administrators.

## Organization and Workspace Model
An organization can have multiple workspaces. Each workspace has:
- Dedicated member roster
- Shared storage allocation
- Independent API keys
- Separate retention and compliance settings

Cross-workspace search is disabled by default. Admins can enable federated search
only for enterprise plans after legal review.

## Role-Based Access Control (RBAC)
CloudSync provides four primary roles:
- Viewer: Read-only access to files and folders shared with them
- Editor: Can upload, edit, rename, and move files
- Admin: Manages workspace users, policies, and integrations
- Owner: Full control including billing, domain claim, and data export

Least-privilege is recommended. New members should be assigned Viewer by default.

## Data Residency and Encryption
Available residency regions are US, EU, and APAC. Residency is selected at
workspace creation. Region migration requires an approved support request.

Encryption details:
- Data in transit: TLS 1.3
- Data at rest: AES-256
- Customer-managed keys: supported only in enterprise tier

## Audit and Monitoring
Audit events are retained for 365 days on Pro and 730 days on Enterprise.
Event categories include:
- Authentication (login success/failure, MFA changes)
- File actions (upload, download, delete, restore)
- Sharing actions (public link create/revoke, invite accept)
- Admin actions (policy updates, role changes, API key rotation)

Recommended weekly checks:
1. Failed login spike by IP range
2. Unusual export volume from a single user
3. New public links created outside business hours

## API Integration Notes
CloudSync provides REST API and webhook events.

Rate limits:
- Starter: 600 requests per minute
- Pro: 2,400 requests per minute
- Enterprise: 6,000 requests per minute

Webhook retry policy:
- Retry attempts: 8
- Backoff: exponential (5s to 10m)
- Dead-letter delivery: enabled after final retry

## Incident Response Playbook
If suspicious access is detected:
1. Force logout affected user sessions
2. Rotate workspace API keys
3. Disable external sharing temporarily
4. Export audit logs for the last 30 days
5. Open severity-2 support ticket with incident timeline

Target internal response SLA: 45 minutes from detection to containment.

## Backup and Recovery
CloudSync snapshots metadata every 4 hours and file indexes every 12 hours.
Point-in-time recovery is available for 30 days on Pro and 90 days on Enterprise.

Recovery objective targets:
- RPO: up to 4 hours
- RTO: under 2 hours for single-workspace recovery

## Cost Control Tips
- Archive inactive project folders quarterly
- Set upload size limits for guest users
- Enable lifecycle rules for stale shared links
- Review top 20 storage-heavy teams each month

## Testing Queries
Use these sample questions after re-ingest to validate retrieval:
- "What are CloudSync API rate limits for each plan?"
- "How long are audit logs retained on Enterprise?"
- "What is the incident response SLA in this guide?"
- "What encryption standards are documented?"
