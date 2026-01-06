import os
from django.http import JsonResponse

from azure.identity import DefaultAzureCredential
from azure.mgmt.resourcegraph import ResourceGraphClient
from azure.mgmt.resourcegraph.models import QueryRequest


def health(request):
    return JsonResponse({"status": "ok"})


def whoami(request):
    """
    Tests authentication works (Managed Identity in Azure, or SP env vars locally).
    We request a token for ARM and return basic token info (safe fields).
    """
    cred = DefaultAzureCredential()
    token = cred.get_token("https://management.azure.com/.default")

    # Don't return the token itself (secret). Return metadata only.
    return JsonResponse({
        "auth": "ok",
        "expires_on": token.expires_on,
        "token_present": True
    })


def list_vms(request):
    """
    Lists VMs via Azure Resource Graph (inventory query).
    Requires:
      - Managed Identity enabled on App Service
      - RBAC role 'Reader' on the subscription(s)
      - Env var AZURE_SUBSCRIPTION_IDS set to comma-separated subscription IDs
    """
    subs_env = os.environ.get("AZURE_SUBSCRIPTION_IDS", "")
    subscriptions = [s.strip() for s in subs_env.split(",") if s.strip()]

    if not subscriptions:
        return JsonResponse(
            {"error": "Missing AZURE_SUBSCRIPTION_IDS. Example: 'sub-id-1,sub-id-2'"},
            status=400
        )

    query = """
    Resources
    | where type =~ 'Microsoft.Compute/virtualMachines'
    | project
        id,
        name,
        subscriptionId,
        resourceGroup,
        location,
        vmSize = tostring(properties.hardwareProfile.vmSize),
        osType = tostring(properties.storageProfile.osDisk.osType),
        tags
    | order by name asc
    """

    cred = DefaultAzureCredential()
    client = ResourceGraphClient(cred)

    req = QueryRequest(subscriptions=subscriptions, query=query)
    resp = client.resources(req)

    # resp.data is usually a list of dicts
    return JsonResponse(resp.data, safe=False)
