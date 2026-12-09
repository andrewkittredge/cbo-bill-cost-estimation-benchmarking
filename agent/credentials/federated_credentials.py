import os

from anthropic.lib.credentials import WorkloadIdentityCredentials

from agent.credentials.aws_identity_token import aws_identity_token


def federated_credentials() -> WorkloadIdentityCredentials:
    """Build credentials for workload identity federation.

    Anthropic trades the AWS token for an access token.

    Raises:
        KeyError: If the federation rule, organization or service account id
            is missing from the environment.
    """
    return WorkloadIdentityCredentials(
        identity_token_provider=aws_identity_token,
        federation_rule_id=os.environ["ANTHROPIC_FEDERATION_RULE_ID"],
        organization_id=os.environ["ANTHROPIC_ORGANIZATION_ID"],
        service_account_id=os.environ["ANTHROPIC_SERVICE_ACCOUNT_ID"],
        workspace_id=os.environ.get("ANTHROPIC_WORKSPACE_ID"),
    )
