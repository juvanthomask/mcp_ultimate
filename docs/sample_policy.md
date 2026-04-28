# Arclight Systems IT Security Policy

## 1. Purpose and Scope

This policy defines baseline security controls for all employees, contractors, and approved third parties who access Arclight Systems information assets. It applies to company-owned systems, approved cloud services, and remote connections into internal environments.

## 2. Identity and Access Requirements

- **Password standard:** All account passwords must be at least **12 characters** and include a mix of uppercase letters, lowercase letters, numbers, and symbols.
- **Rotation requirement:** Passwords must be changed every **90 days** unless the account is protected by approved passwordless authentication controls.
- **MFA mandate:** **Multi-factor authentication (MFA) is required for all internal tools** and externally exposed administration interfaces.
- Least-privilege access must be enforced; access requests require manager approval and periodic review.

## 3. Remote Access

All remote connections to internal corporate resources must use the company-approved VPN service. Split tunneling is disabled by default for managed devices. Access from unmanaged devices is prohibited unless a formal exception is documented and approved by Security and IT Operations.

## 4. Data Classification

Arclight data must be labeled and handled using these classification levels:

1. **Public** - Information approved for external distribution.
2. **Internal** - Business information for routine internal use.
3. **Confidential** - Sensitive business or customer information requiring restricted access.
4. **Restricted** - Highly sensitive information with the strongest access and handling controls.

Teams must apply classification labels at creation time and follow storage and sharing controls appropriate for each level.

## 5. Incident Response Procedure

When a suspected security incident occurs, teams must follow this four-step process:

1. **Identify** - Detect and validate suspicious activity.
2. **Contain** - Isolate impacted systems or accounts to limit spread.
3. **Eradicate** - Remove malicious artifacts, revoke compromised access, and remediate root cause.
4. **Recover and Report** - Restore normal operations, document timeline and impact, and complete post-incident review.

Incidents involving Confidential or Restricted data must be escalated to Security immediately.

## 6. Policy Ownership

Policy Owner: **CISO, Dana Reyes**  
Review cadence: Semiannual, or sooner if material risk or regulatory changes occur.
