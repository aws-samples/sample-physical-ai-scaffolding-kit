"""
Launch Workstation Lambda

Starts an EC2 instance from the Image Builder AMI with minimal parameters.

Input event:
{
  "imageName": "isaacsim6.2",    # required: image name (matches ImageNames in config)
  "instanceName": "my-ws",       # required: instance name tag
  "instanceType": "g6e.4xlarge", # optional: override instance type
  "diskSizeGb": 512,             # optional: override root volume size (GiB)
  "subnetId": "subnet-xxx"       # optional: launch here only, no AZ fallback
}

Without subnetId, every subnet whose AZ offers the instance type is tried in
turn until one has capacity.

Returns:
{
  "instanceId": "i-xxxx",
  "publicIp": "x.x.x.x",
  "waitCommand": "aws ec2 wait instance-status-ok ...",
  "connectCommand": "aws lambda invoke --function-name <connect-fn> ..."
}
"""

import os

import boto3
from botocore.exceptions import ClientError

ec2 = boto3.client("ec2")
ssm = boto3.client("ssm")

# Capacity is per-AZ, so another subnet may still have room. Everything else --
# vCPU quotas, IAM denials, a bad AMI or subnet -- is regional or account-wide:
# walking the remaining AZs would repeat the same failure and bury the real
# cause behind the last AZ's message.
RETRY_IN_NEXT_AZ = frozenset({"InsufficientInstanceCapacity", "Unsupported"})


def find_subnets_for_instance_type(subnet_ids, instance_type):
    """Return one subnet per AZ that offers the instance type, ordered by AZ name.

    Sorted rather than in set-iteration order so that two identical invocations
    attempt the same AZs in the same sequence. An unordered walk made launches
    succeed or fail depending on which AZ happened to come out first.
    """
    subnets_response = ec2.describe_subnets(SubnetIds=subnet_ids)
    subnets_by_az = {}
    for subnet in subnets_response["Subnets"]:
        az = subnet["AvailabilityZone"]
        subnets_by_az.setdefault(az, []).append(subnet["SubnetId"])

    offerings_response = ec2.describe_instance_type_offerings(
        LocationType="availability-zone",
        Filters=[
            {"Name": "instance-type", "Values": [instance_type]},
            {"Name": "location", "Values": list(subnets_by_az.keys())},
        ],
    )

    available_azs = {o["Location"] for o in offerings_response["InstanceTypeOfferings"]}
    usable_azs = sorted(available_azs & subnets_by_az.keys())

    if not usable_azs:
        raise ValueError(
            f"Instance type {instance_type} is not available in any of the "
            f"configured subnets. Available AZs for this instance type: "
            f"{sorted(available_azs)}, configured AZs: {sorted(subnets_by_az.keys())}"
        )

    return [subnets_by_az[az][0] for az in usable_azs]


def run_instance_in_first_available_subnet(subnet_ids, run_kwargs, security_group_id):
    """Launch in the first subnet with capacity. Returns (response, subnet_id)."""
    capacity_errors = []

    for subnet_id in subnet_ids:
        attempt_kwargs = {
            **run_kwargs,
            "NetworkInterfaces": [
                {
                    "DeviceIndex": 0,
                    "SubnetId": subnet_id,
                    "Groups": [security_group_id],
                    "AssociatePublicIpAddress": True,
                }
            ],
        }
        try:
            return ec2.run_instances(**attempt_kwargs), subnet_id
        except ClientError as error:
            error_info = error.response.get("Error", {})
            code = error_info.get("Code", "")
            if code not in RETRY_IN_NEXT_AZ:
                raise
            print(f"{subnet_id}: {code}. Trying the next subnet.")
            capacity_errors.append(f"  {subnet_id}: {error_info.get('Message', code)}")

    attempted = ", ".join(subnet_ids)
    raise RuntimeError(
        f"No capacity for {run_kwargs['InstanceType']} in any subnet whose AZ "
        f"offers it (tried {attempted}). Retry later, choose a different "
        f"instanceType, or pass subnetId to target one subnet.\n"
        + "\n".join(capacity_errors)
    )


def handler(event, context):
    image_name = event.get("imageName")
    instance_name = event.get("instanceName")
    instance_type = event.get("instanceType", os.environ["DEFAULT_INSTANCE_TYPE"])
    disk_size_gb = event.get("diskSizeGb")
    subnet_id = event.get("subnetId")

    if not image_name or not instance_name:
        raise ValueError("imageName and instanceName are required")

    # Resolve AMI ID from SSM Parameter Store
    ami_parameter_prefix = os.environ["AMI_PARAMETER_PREFIX"]
    ami_parameter_name = f"{ami_parameter_prefix}{image_name}"

    try:
        ami_response = ssm.get_parameter(Name=ami_parameter_name)
        ami_id = ami_response["Parameter"]["Value"]
    except ssm.exceptions.ParameterNotFound:
        raise ValueError(
            f"AMI not found for image '{image_name}'. "
            f"Parameter {ami_parameter_name} does not exist. "
            f"Build the AMI first using Image Builder."
        )

    if ami_id == "NOT_BUILT_YET":
        raise ValueError(
            f"AMI for image '{image_name}' has not been built yet. "
            f"Run the Image Builder pipeline first."
        )

    # Resolve subnet
    security_group_id = os.environ["SECURITY_GROUP_ID"]
    instance_profile_arn = os.environ["INSTANCE_PROFILE_ARN"]
    s3files_fs_id = os.environ["S3FILES_FS_ID"]
    region = os.environ["AWS_REGION"]
    vpc_subnet_ids = os.environ["VPC_SUBNET_IDS"].split(",")

    if subnet_id:
        # Reject a subnet outside the workstation VPC: the security group and the
        # S3 Files mount target belong to it, so launching elsewhere would either
        # fail late or place the instance outside the intended network.
        if subnet_id not in vpc_subnet_ids:
            raise ValueError(
                f"Subnet {subnet_id} is not one of the workstation subnets: {vpc_subnet_ids}"
            )
        # An explicit subnet is a deliberate choice -- launching somewhere else
        # would put the instance in an AZ the caller did not ask for.
        candidate_subnets = [subnet_id]
    else:
        candidate_subnets = find_subnets_for_instance_type(
            vpc_subnet_ids, instance_type
        )

    # UserData script to mount S3 Files
    userdata = f"""#!/bin/bash
set -euo pipefail
LOG="/var/log/workstation-bootstrap.log"
SUMMARY="/var/log/workstation-bootstrap.summary"
STATE_DIR="/var/lib/workstation-bootstrap"
mkdir -p "$STATE_DIR"
exec > >(tee -a "$LOG") 2>&1
export DEBIAN_FRONTEND=noninteractive

# Wait for network connectivity (DNS + outbound)
for i in $(seq 1 30); do
  if curl -s --max-time 3 https://checkip.amazonaws.com/ > /dev/null 2>&1; then
    break
  fi
  echo "Waiting for network... ($i/30)"
  sleep 2
done

if [[ ! -f "$STATE_DIR/mount-s3files.done" ]]; then
  echo "Installing EFS utils and mounting S3 Files..."
  apt-get update -yq
  curl -fsSL https://amazon-efs-utils.aws.com/efs-utils-installer.sh | sh -s -- --install
  mkdir -p /mnt/s3files
  for i in $(seq 1 10); do
    mount -t s3files {s3files_fs_id} /mnt/s3files && break
    echo "Retry $i/10 for S3 Files mount..."
    sleep 10
  done
  chown ubuntu:ubuntu /mnt/s3files || chmod 777 /mnt/s3files
  touch "$STATE_DIR/mount-s3files.done"
  echo "STEP_OK:mount-s3files" >> "$SUMMARY"
fi
echo "Bootstrap complete."
"""

    # Launch EC2 instance
    run_kwargs = {
        "ImageId": ami_id,
        "InstanceType": instance_type,
        "MinCount": 1,
        "MaxCount": 1,
        "IamInstanceProfile": {"Arn": instance_profile_arn},
        "MetadataOptions": {"HttpTokens": "required"},
        "UserData": userdata,
        "TagSpecifications": [
            {
                "ResourceType": "instance",
                "Tags": [
                    {"Key": "Name", "Value": instance_name},
                    {"Key": "ImageName", "Value": image_name},
                    {"Key": "ManagedBy", "Value": "workstation-imagebuilder"},
                ],
            }
        ],
    }

    if disk_size_gb:
        run_kwargs["BlockDeviceMappings"] = [
            {
                "DeviceName": "/dev/sda1",
                "Ebs": {
                    "VolumeSize": int(disk_size_gb),
                    "VolumeType": "gp3",
                    "DeleteOnTermination": True,
                },
            }
        ]

    run_response, subnet_id = run_instance_in_first_available_subnet(
        candidate_subnets, run_kwargs, security_group_id
    )

    instance_id = run_response["Instances"][0]["InstanceId"]

    # Wait for instance to be running so we can retrieve its public IP
    waiter = ec2.get_waiter("instance_running")
    waiter.wait(InstanceIds=[instance_id], WaiterConfig={"Delay": 5, "MaxAttempts": 60})

    desc = ec2.describe_instances(InstanceIds=[instance_id])
    public_ip = desc["Reservations"][0]["Instances"][0].get("PublicIpAddress", "")

    connect_function_name = os.environ["CONNECT_FUNCTION_NAME"]

    return {
        "instanceId": instance_id,
        "subnetId": subnet_id,
        "publicIp": public_ip,
        "waitCommand": f"aws ec2 wait instance-status-ok --instance-ids {instance_id} --region {region}",
        "connectCommand": (
            f"aws lambda invoke --function-name {connect_function_name} "
            f'--payload \'{{"instanceId":"{instance_id}"}}\' '
            f"--cli-binary-format raw-in-base64-out /dev/stdout"
        ),
    }
