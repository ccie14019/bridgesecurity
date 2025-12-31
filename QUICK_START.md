# Quick Start Guide

Get up and running with the bridge security examples in minutes.

## Prerequisites

### Required Software
```bash
# Check versions
docker --version          # Docker 20.10+
docker-compose --version  # Docker Compose 2.0+
python3 --version        # Python 3.11+
terraform --version      # Terraform 1.5+
ansible --version        # Ansible 2.15+
```

### Installation

**Ubuntu/Debian:**
```bash
# Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Python dependencies
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv

# Terraform
wget -O- https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt-get update && sudo apt-get install terraform

# Ansible
python3 -m pip install ansible
```

**macOS:**
```bash
# Homebrew
brew install docker docker-compose python terraform ansible
```

## 5-Minute Setup

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/bridge-security-code-examples.git
cd bridge-security-code-examples
```

### 2. Set Up Python Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run Your First Example

**BGP Monitoring (Chapter 3):**
```bash
cd chapter3
python example_002.py --help
```

**DDoS Protection (Chapter 4):**
```bash
cd chapter4
# Review the Terraform configuration
cat example_008.tf
# Initialize (don't apply yet - review first!)
terraform init
```

**Monitoring Stack (Chapter 9):**
```bash
cd monitoring
docker-compose -f chapter9_example_010.yaml up -d
# Access Grafana at http://localhost:3000
# Default credentials: admin/admin
```

## Common Tasks

### Running Security Scripts

**BGP Route Monitoring:**
```bash
cd scripts
python chapter3_example_008.py --config ../configs/chapter3_example_003.yaml
```

**Incident Response:**
```bash
cd scripts
./chapter10_example_067.sh --incident-id INC-2025-001
```

### Deploying Infrastructure

**⚠️ WARNING:** Review and customize before deploying!

```bash
cd infrastructure
# Review the configuration
cat chapter4_example_001.tf

# Initialize Terraform
terraform init

# Plan (see what will be created)
terraform plan

# Apply (only after review!)
terraform apply
```

### Starting Monitoring

```bash
cd monitoring
# Start Prometheus + Grafana
docker-compose -f chapter9_example_010.yaml up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f grafana
```

## Example Workflows

### 1. Set Up BGP Security Lab (Chapter 3)
```bash
# 1. Start the BGP lab environment
cd chapter3
docker-compose up -d

# 2. Configure RPKI validation
./example_004.sh

# 3. Monitor BGP routes
python example_002.py --monitor

# 4. Test hijack detection
./example_014.sh --simulate-hijack
```

### 2. Deploy Multi-Layer DDoS Protection (Chapter 4)
```bash
# 1. Review Terraform config
cd infrastructure
cat chapter4_example_001.tf

# 2. Deploy infrastructure
terraform init
terraform plan
terraform apply

# 3. Configure rate limiting
cd ../configs
# Edit chapter4_example_004.conf with your values

# 4. Deploy monitoring
cd ../monitoring
docker-compose -f chapter4_example_002.yaml up -d
```

### 3. Set Up Complete Monitoring Stack (Chapter 9)
```bash
# 1. Start monitoring services
cd monitoring
docker-compose -f chapter9_example_010.yaml up -d

# 2. Configure Prometheus targets
# Edit chapter9_example_016.yaml

# 3. Import Grafana dashboards
# Access http://localhost:3000
# Import dashboards from chapter9/

# 4. Set up alerting
cd ../scripts
python chapter9_example_065.sh --configure-alerts
```

## Troubleshooting

### Docker Issues
```bash
# Check Docker is running
docker ps

# Restart Docker service
sudo systemctl restart docker

# Clean up old containers
docker system prune -a
```

### Python Issues
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Check Python version
python3 --version  # Should be 3.11+
```

### Terraform Issues
```bash
# Reinitialize
terraform init -upgrade

# Check state
terraform state list

# Destroy and recreate
terraform destroy
terraform apply
```

## Security Checklist

Before running any examples:

- [ ] Review all code for security implications
- [ ] Change default passwords and API keys
- [ ] Use isolated test environments
- [ ] Never run with production credentials
- [ ] Understand what each command does
- [ ] Have backups of any existing configurations
- [ ] Monitor resource usage
- [ ] Plan rollback procedures

## Next Steps

1. **Read the Book**: Get the full context at https://bridgesecurity.network
2. **Join the Community**: Open issues, contribute improvements
3. **Stay Updated**: Watch the repo for security updates
4. **Practice Safely**: Use test environments first
5. **Share Knowledge**: Help others learn bridge security

## Getting Help

- **Issues**: https://github.com/yourusername/bridge-security-code-examples/issues
- **Discussions**: https://github.com/yourusername/bridge-security-code-examples/discussions
- **Book Website**: https://bridgesecurity.network
- **Author**: https://www.linkedin.com/in/david-c-192601240/

---

**Remember**: Security is a journey, not a destination. Start small, test thoroughly, and build incrementally. 🔐