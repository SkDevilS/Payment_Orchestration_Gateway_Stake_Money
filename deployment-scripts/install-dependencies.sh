#!/bin/bash

# MoneyStake Production Dependencies Installation Script
# Run this script on your EC2 instance

set -e

echo "=== MoneyStake Production Setup ==="
echo "Installing system dependencies..."

# Update system
sudo yum update -y

# Install Python 3.9+ and development tools
sudo yum groupinstall -y "Development Tools"
sudo yum install -y python3 python3-pip python3-devel
sudo yum install -y git nginx mysql-client htop

# Install Node.js for frontend builds
curl -fsSL https://rpm.nodesource.com/setup_18.x | sudo bash -
sudo yum install -y nodejs

# Install Python packages globally
sudo pip3 install --upgrade pip setuptools wheel

# Install production WSGI server and async support
sudo pip3 install gunicorn gevent eventlet

# Install monitoring tools
sudo pip3 install psutil

# Install AWS CLI v2
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
rm -rf aws awscliv2.zip

# Create application directories
sudo mkdir -p /var/www/moneystake
sudo mkdir -p /var/log/moneystake
sudo mkdir -p /var/backups/moneystake

# Set permissions
sudo chown -R ec2-user:ec2-user /var/www/moneystake
sudo chown -R ec2-user:ec2-user /var/log/moneystake
sudo chown -R ec2-user:ec2-user /var/backups/moneystake

# Install CloudWatch agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/amazon_linux/amd64/latest/amazon-cloudwatch-agent.rpm
sudo rpm -U ./amazon-cloudwatch-agent.rpm
rm -f amazon-cloudwatch-agent.rpm

# Install fail2ban for security
sudo yum install -y epel-release
sudo yum install -y fail2ban

echo "=== Dependencies installed successfully ==="
echo "Next steps:"
echo "1. Clone your application repository to /var/www/moneystake"
echo "2. Install Python requirements: pip3 install -r requirements.txt"
echo "3. Configure environment variables"
echo "4. Set up systemd services"