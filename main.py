import boto3
from kubernetes import client, config
import json

ec2 = boto3.client('ec2')
ecs = boto3.client('ecs')
cloudwatch = boto3.client('logs')

def get_ec2_instances():
    response = ec2.describe_instances()
    instances = []
    for r in response['Reservations']:
        for i in r['Instances']:
            instances.append({
                "id": i['InstanceId'],
                "type": i['InstanceType'],
                "state": i['State']['Name']
            })
    return instances

def get_ecs_services():
    clusters = ecs.list_clusters()['clusterArns']
    data = []
    for cluster in clusters:
        services = ecs.list_services(cluster=cluster)['serviceArns']
        for service in services:
            detail = ecs.describe_services(cluster=cluster, services=[service])
            svc = detail['services'][0]
            data.append({
                "name": svc['serviceName'],
                "running": svc['runningCount'],
                "desired": svc['desiredCount']
            })
    return data

def run():
    data = {
        "ec2": get_ec2_instances(),
        "ecs": get_ecs_services()
    }
    print(json.dumps(data, indent=2))

if __name__ == "__main__":
    run()
