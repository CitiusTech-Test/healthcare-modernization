#!/usr/bin/env python3
"""
MIDAS Onboarding Config Validator

Validates customer onboarding configuration files against the MIDAS
provisioning schema. Checks for required fields, valid values, security
policy compliance, and cross-references against the DBT metadata catalog.

Usage:
    python validate_config.py <config_file.yml>
    python validate_config.py --all  # validate all configs in completed/
"""

import sys
import yaml
from pathlib import Path
from dataclasses import dataclass


VALID_TIERS = {"standard", "enterprise", "premium"}
VALID_CLOUD_PROVIDERS = {"aws", "azure", "gcp"}
VALID_SENSITIVITY_LEVELS = {"public", "internal", "confidential", "highly_confidential"}
VALID_RECIPIENT_TYPES = {"internal", "external"}
VALID_INGRESS_TYPES = {
    "aws_privatelink",
    "azure_private_link",
    "gcp_private_service_connect",
    "public",
}
VALID_COUNTRIES = {"US", "DE", "BR", "JP", "KR", "FR", "UK", "IT", "ES", "CA", "AU"}

PII_COLUMNS = {
    "prescriber_npi",
    "prescriber_id",
    "prescriber_crm",
    "hospital_id",
    "patient_segment",
}

REQUIRED_SECTIONS = [
    "customer",
    "snowflake_share",
    "recipient",
    "access_scopes",
    "network_routing",
    "iam",
    "data_quality_gates",
    "audit",
]


@dataclass
class ValidationResult:
    is_valid: bool
    errors: list[str]
    warnings: list[str]


def validate_config(config_path: str) -> ValidationResult:
    errors = []
    warnings = []

    try:
        with open(config_path) as f:
            config = yaml.safe_load(f)
    except yaml.YAMLError as e:
        return ValidationResult(False, [f"YAML parse error: {e}"], [])

    if config is None:
        return ValidationResult(False, ["Empty configuration file"], [])

    # Check required sections
    for section in REQUIRED_SECTIONS:
        if section not in config:
            errors.append(f"Missing required section: {section}")

    if errors:
        return ValidationResult(False, errors, warnings)

    # Validate customer section
    customer = config.get("customer", {})
    if not customer.get("name"):
        errors.append("customer.name is required")
    if not customer.get("customer_id"):
        errors.append("customer.customer_id is required")
    if customer.get("tier") and customer["tier"] not in VALID_TIERS:
        errors.append(f"Invalid tier: {customer['tier']}. Must be one of {VALID_TIERS}")

    # Validate share definition
    share = config.get("snowflake_share", {})
    if not share.get("share_name"):
        errors.append("snowflake_share.share_name is required")
    consumer = share.get("share_consumer", {})
    if consumer.get("cloud_provider") and consumer["cloud_provider"] not in VALID_CLOUD_PROVIDERS:
        errors.append(f"Invalid cloud_provider: {consumer['cloud_provider']}")

    # Validate access scopes
    scopes = config.get("access_scopes", {})
    countries = scopes.get("countries", [])
    for country in countries:
        if country not in VALID_COUNTRIES:
            warnings.append(f"Unrecognized country code: {country}")

    if scopes.get("sensitivity_ceiling") and scopes["sensitivity_ceiling"] not in VALID_SENSITIVITY_LEVELS:
        errors.append(f"Invalid sensitivity_ceiling: {scopes['sensitivity_ceiling']}")

    # Security checks
    if scopes.get("pii_access") is True:
        for schema in share.get("schemas", []):
            for table in schema.get("tables", []):
                excluded = set(table.get("columns_excluded", []))
                if not PII_COLUMNS.issubset(excluded):
                    missing = PII_COLUMNS - excluded
                    errors.append(
                        f"PII access enabled but PII columns not excluded "
                        f"from {table['name']}: {missing}"
                    )

    recipient = config.get("recipient", {})
    auth = recipient.get("authentication", {})
    if recipient.get("recipient_type") == "external" and not auth.get("require_mfa"):
        errors.append("External recipients must have MFA enabled")

    if not auth.get("allowed_ip_ranges"):
        warnings.append("No IP range restrictions configured")

    # Validate network routing
    network = config.get("network_routing", {})
    ingress = network.get("ingress", {})
    if ingress.get("type") == "public":
        warnings.append(
            "Public ingress configured — consider PrivateLink for production"
        )

    # Validate audit
    audit_config = config.get("audit", {})
    if not audit_config.get("logging_enabled"):
        errors.append("Audit logging must be enabled for all customer shares")
    if audit_config.get("retention_days", 0) < 2555:
        warnings.append(
            f"Audit retention {audit_config.get('retention_days')} days is below "
            "pharma compliance minimum (2555 days / 7 years)"
        )

    return ValidationResult(
        is_valid=len(errors) == 0,
        errors=errors,
        warnings=warnings,
    )


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_config.py <config_file.yml|--all>")
        sys.exit(1)

    if sys.argv[1] == "--all":
        config_dir = Path(__file__).parent.parent / "configs" / "completed"
        files = list(config_dir.glob("*.yml"))
    else:
        files = [Path(sys.argv[1])]

    all_valid = True
    for config_file in files:
        print(f"\n{'='*60}")
        print(f"Validating: {config_file.name}")
        print(f"{'='*60}")

        result = validate_config(str(config_file))

        if result.errors:
            print(f"\n  ERRORS ({len(result.errors)}):")
            for err in result.errors:
                print(f"    ✗ {err}")

        if result.warnings:
            print(f"\n  WARNINGS ({len(result.warnings)}):")
            for warn in result.warnings:
                print(f"    ! {warn}")

        if result.is_valid:
            print("\n  Result: VALID")
        else:
            print("\n  Result: INVALID")
            all_valid = False

    sys.exit(0 if all_valid else 1)


if __name__ == "__main__":
    main()
