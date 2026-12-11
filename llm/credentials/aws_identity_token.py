import boto3

ANTHROPIC_AUDIENCE = "https://api.anthropic.com"


def aws_identity_token() -> str:
    """Get a short-lived JWT, signed by AWS, naming the IAM role this process runs as.

    Returns:
        The token, valid for 15 minutes.

    Raises:
        BotoCoreError: If STS can't be reached.
        ClientError: If STS refuses to issue the token.
    """
    sts = boto3.client("sts")
    response = sts.get_web_identity_token(
        Audience=[ANTHROPIC_AUDIENCE],
        SigningAlgorithm="RS256",
        DurationSeconds=900,
    )
    return response["WebIdentityToken"]
