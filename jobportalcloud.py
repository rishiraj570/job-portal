import os
import boto3
from botocore.exceptions import ClientError

# Dummy database for users, companies, and jobs
users = {}
companies = {}
jobs = []

# AWS client initialization
iam_client = boto3.client('iam')
ec2_client = boto3.client('ec2', region_name='ap-south-1')  # Mumbai region

# User authentication and AWS IAM for user management

def create_iam_user(username):
    try:
        # Debugging: print the request
        print(f"Attempting to create user: {username}")
        
        # Create IAM user
        response = iam_client.create_user(UserName=username)
        
        # Debugging: print response from AWS
        print(f"User created response: {response}")
        return response['User']
    except iam_client.exceptions.EntityAlreadyExistsException:
        print(f"User {username} already exists in IAM.")
        return None
    except ClientError as e:
        print(f"Error creating IAM user {username}: {e}")  # Detailed error message
        return None

def delete_iam_user(username):
    try:
        iam_client.delete_user(UserName=username)
        return f"User {username} deleted from IAM successfully!"
    except iam_client.exceptions.NoSuchEntityException:
        return f"User {username} not found in IAM!"

def signup(username, password):
    if username in users:
        return "Username already exists!"
    
    users[username] = password
    companies[username] = f"{username} Company"
    
    # Create IAM user
    iam_response = create_iam_user(username)
    
    # List all IAM users to verify if the new user was created
    try:
        users_list = iam_client.list_users()
        print(f"Current users: {users_list}")
    except Exception as e:
        print(f"Error listing IAM users: {str(e)}")
    
    return f"Signup successful! {iam_response}"

def login(username, password):
    if users.get(username) == password:
        return f"Welcome {username}!"
    return "Invalid credentials!"

# Job management functions
def add_job(username, title, description):
    if username not in users:
        return "User not found! Please sign up."
    job = {"title": title, "description": description, "company": companies[username]}
    jobs.append(job)
    return "Job added successfully!"

def list_jobs():
    return jobs if jobs else "No jobs available!"

# EC2 management functions

def launch_ec2_instance():
    try:
        print("Launching instance with:")
        print(f"  ImageId: ami-00427e38fe4ed73c1")
        print(f"  InstanceType: t2.micro")
        print(f"  SecurityGroupIds: ['sg-068a70683b8e2c66f']")
        print(f"  KeyName: fghjkkb")

        response = ec2_client.run_instances(
            ImageId='ami-00427e38fe4ed73c1',
            InstanceType='t2.micro',
            MinCount=1,
            MaxCount=1,
            SecurityGroupIds=['sg-068a70683b8e2c66f'],
            KeyName='fghjkkb'
        )
        instance_id = response['Instances'][0]['InstanceId']
        return f"EC2 instance launched successfully with Instance ID: {instance_id}"
    except Exception as e:
        return f"Error launching EC2 instance: {str(e)}"

def terminate_ec2_instance(instance_id):
    try:
        ec2_client.terminate_instances(InstanceIds=[instance_id])
        return f"EC2 instance {instance_id} terminated successfully!"
    except Exception as e:
        return f"Error terminating EC2 instance: {str(e)}"

# Simple CLI Demo with IAM and EC2 management
def main():
    while True:
        print("\n1. Signup\n2. Login\n3. Add Job\n4. View Jobs\n5. Launch EC2 Instance\n6. Terminate EC2 Instance\n7. Exit")
        choice = input("Choose an option: ")
        
        # Debugging: print the choice entered
        print(f"DEBUG: You chose option {choice}")

        if choice == "1":
            username = input("Enter username: ")
            password = input("Enter password: ")
            print(signup(username, password))
        elif choice == "2":
            username = input("Enter username: ")
            password = input("Enter password: ")
            print(login(username, password))
        elif choice == "3":
            username = input("Enter username: ")
            title = input("Enter job title: ")
            description = input("Enter job description: ")
            print(add_job(username, title, description))
        elif choice == "4":
            print(list_jobs())
        elif choice == "5":
            print(launch_ec2_instance())
        elif choice == "6":
            instance_id = input("Enter EC2 Instance ID to terminate: ")
            print(terminate_ec2_instance(instance_id))
        elif choice == "7":
            print("Exiting the application.")
            break
        else:
            print("Invalid choice! Try again.")

if __name__ == "__main__":
    main()