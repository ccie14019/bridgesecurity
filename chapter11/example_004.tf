# From: chapter11
# Language: hcl

# Complete Terraform deployment for bridge infrastructure

terraform {
  required_version = ">= 1.0"
  
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  
  backend "s3" {
    bucket         = "bridge-terraform-state"
    key            = "production/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "terraform-locks"
  }
}

# Variables
variable "environment" {
  default = "production"
}

variable "validator_count" {
  default = 10
}

variable "regions" {
  default = ["us-east-1", "eu-west-1", "ap-southeast-1"]
}

# Modules
module "network" {
  source = "./modules/network"
  
  environment      = var.environment
  regions          = var.regions
  enable_vpn_mesh  = true
  enable_ddos_protection = true
}

module "validators" {
  source = "./modules/validators"
  
  environment     = var.environment
  validator_count = var.validator_count
  regions         = var.regions
  vpc_id          = module.network.vpc_id
  subnet_ids      = module.network.private_subnet_ids
  
  depends_on = [module.network]
}

module "monitoring" {
  source = "./modules/monitoring"
  
  environment = var.environment
  vpc_id      = module.network.vpc_id
  subnet_ids  = module.network.private_subnet_ids
  
  depends_on = [module.validators]
}

module "security" {
  source = "./modules/security"
  
  environment = var.environment
  vpc_id      = module.network.vpc_id
  
  enable_waf           = true
  enable_shield        = true
  enable_guardduty     = true
  enable_security_hub  = true
  
  depends_on = [module.network]
}

# Outputs
output "validator_endpoints" {
  value = module.validators.endpoints
}

output "monitoring_dashboard" {
  value = module.monitoring.grafana_url
}

output "api_endpoint" {
  value = module.network.api_endpoint
}
