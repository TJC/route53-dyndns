#!/usr/bin/env python3
import json
import re
import socket
import sys
from datetime import datetime

import boto3
import botocore
from requests import get


# Ensure the IP returned by icanhazip.com is approximately an IP.
# Comes from Cloudflare so should be safe, but better to be sure.
def safeIP(untrustedIP):
    pattern = r"^(?:\d{1,3}\.){3}\d{1,3}$"
    if re.match(pattern, untrustedIP) != None:
        return untrustedIP
    else:
        print("Invalid IP returned from icanhazip.com: " + untrustedIP)
        quit(2)


# Perform an update
def updateRoute53(settings, ipAddress):
    route53Request = {}
    try:
        # Create the route 53 request
        route53Request["Comment"] = "Update " + str(
            datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        )
        route53Request["Changes"] = []
        for domainName in settings["names"]:
            change = {}
            change["Action"] = "UPSERT"
            change["ResourceRecordSet"] = {}
            change["ResourceRecordSet"]["Name"] = domainName
            change["ResourceRecordSet"]["Type"] = settings["type"]
            change["ResourceRecordSet"]["TTL"] = settings["ttl"]
            change["ResourceRecordSet"]["ResourceRecords"] = []
            resourceRecord = {}
            resourceRecord["Value"] = ipAddress

            change["ResourceRecordSet"]["ResourceRecords"].append(resourceRecord)
            route53Request["Changes"].append(change)

        client = boto3.client(
            "route53",
            aws_access_key_id=settings["aws_key_id"],
            aws_secret_access_key=settings["aws_secret"],
        )
        return client.change_resource_record_sets(
            HostedZoneId=settings["zoneId"], ChangeBatch=route53Request
        )

    except botocore.exceptions.ClientError as e:
        print(e.response["Error"]["Message"])
        quit(2)


def main():
    settings = {}

    with open("settings.json") as settingsFile:
        settings = json.load(settingsFile)

    # Retrieve the IP address from the external server
    ipAddress = safeIP(get("https://icanhazip.com/").text.strip())

    # Get the curent IP address
    dnsIP = socket.gethostbyname(settings["names"][0])

    if len(sys.argv) > 1 and sys.argv[1] == "--force":
        print(f"Forced update to {ipAddress}")
    elif ipAddress == dnsIP:
        print(f"No update necessary. {dnsIP} == {ipAddress}")
        quit(0)
    else:
        print(f"IP update required. {dnsIP} -> {ipAddress}")

    response = updateRoute53(settings, ipAddress)

    if response["ResponseMetadata"]["HTTPStatusCode"] == 200:
        print("Status: " + response["ChangeInfo"]["Status"])


if __name__ == "__main__":
    main()
