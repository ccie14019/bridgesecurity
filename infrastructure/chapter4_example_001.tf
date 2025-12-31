# From: chapter4
# Language: hcl

# main.tf - DDoS-Resistant Bridge Infrastructure

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.primary_region
}

provider "aws" {
  alias  = "secondary"
  region = var.secondary_region
}

# Variables
variable "primary_region" {
  default = "us-east-1"
}

variable "secondary_region" {
  default = "eu-west-1"
}

variable "validator_count" {
  default = 10
}

# VPC for Validator Network
resource "aws_vpc" "validator_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name = "bridge-validator-vpc"
  }
}

# Private Subnets for Validators
resource "aws_subnet" "validator_subnet" {
  count             = 3
  vpc_id            = aws_vpc.validator_vpc.id
  cidr_block        = "10.0.${count.index}.0/24"
  availability_zone = data.aws_availability_zones.available.names[count.index]

  tags = {
    Name = "validator-subnet-${count.index}"
  }
}

# Public Subnets for Load Balancers
resource "aws_subnet" "public_subnet" {
  count                   = 3
  vpc_id                  = aws_vpc.validator_vpc.id
  cidr_block              = "10.0.${count.index + 10}.0/24"
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = true

  tags = {
    Name = "public-subnet-${count.index}"
  }
}

# Internet Gateway
resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.validator_vpc.id

  tags = {
    Name = "validator-igw"
  }
}

# NAT Gateways for Outbound Traffic
resource "aws_eip" "nat_eip" {
  count  = 3
  domain = "vpc"

  tags = {
    Name = "nat-eip-${count.index}"
  }
}

resource "aws_nat_gateway" "nat" {
  count         = 3
  allocation_id = aws_eip.nat_eip[count.index].id
  subnet_id     = aws_subnet.public_subnet[count.index].id

  tags = {
    Name = "nat-gateway-${count.index}"
  }
}

# Route Tables
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.validator_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }

  tags = {
    Name = "public-route-table"
  }
}

resource "aws_route_table" "private" {
  count  = 3
  vpc_id = aws_vpc.validator_vpc.id

  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.nat[count.index].id
  }

  tags = {
    Name = "private-route-table-${count.index}"
  }
}

# Route Table Associations
resource "aws_route_table_association" "public" {
  count          = 3
  subnet_id      = aws_subnet.public_subnet[count.index].id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "private" {
  count          = 3
  subnet_id      = aws_subnet.validator_subnet[count.index].id
  route_table_id = aws_route_table.private[count.index].id
}

# Security Groups
resource "aws_security_group" "validator_sg" {
  name        = "validator-security-group"
  description = "Security group for validator instances"
  vpc_id      = aws_vpc.validator_vpc.id

  # Allow validator-to-validator communication
  ingress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["10.0.0.0/16"]
  }

  # Allow VPN connections
  ingress {
    from_port   = 51820
    to_port     = 51820
    protocol    = "udp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Allow outbound traffic
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "validator-sg"
  }
}

resource "aws_security_group" "alb_sg" {
  name        = "alb-security-group"
  description = "Security group for Application Load Balancer"
  vpc_id      = aws_vpc.validator_vpc.id

  # Allow HTTPS from anywhere
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Allow HTTP (redirect to HTTPS)
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Allow outbound to validators
  egress {
    from_port       = 0
    to_port         = 0
    protocol        = "-1"
    security_groups = [aws_security_group.validator_sg.id]
  }

  tags = {
    Name = "alb-sg"
  }
}

# AWS Shield Advanced (DDoS Protection)
resource "aws_shield_protection" "alb_protection" {
  name         = "bridge-alb-protection"
  resource_arn = aws_lb.validator_alb.arn
}

# Application Load Balancer
resource "aws_lb" "validator_alb" {
  name               = "validator-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb_sg.id]
  subnets            = aws_subnet.public_subnet[*].id

  enable_deletion_protection = true
  enable_http2              = true
  enable_cross_zone_load_balancing = true

  tags = {
    Name = "validator-alb"
  }
}

# Target Group for Validators
resource "aws_lb_target_group" "validator_tg" {
  name     = "validator-target-group"
  port     = 8080
  protocol = "HTTP"
  vpc_id   = aws_vpc.validator_vpc.id

  health_check {
    enabled             = true
    healthy_threshold   = 2
    unhealthy_threshold = 2
    timeout             = 5
    interval            = 30
    path                = "/health"
    matcher             = "200"
  }

  stickiness {
    type            = "lb_cookie"
    cookie_duration = 86400
    enabled         = true
  }

  tags = {
    Name = "validator-tg"
  }
}

# ALB Listener
resource "aws_lb_listener" "https" {
  load_balancer_arn = aws_lb.validator_alb.arn
  port              = "443"
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS-1-2-2017-01"
  certificate_arn   = var.ssl_certificate_arn

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.validator_tg.arn
  }
}

# WAF for Application Layer Protection
resource "aws_wafv2_web_acl" "validator_waf" {
  name  = "validator-waf"
  scope = "REGIONAL"

  default_action {
    allow {}
  }

  # Rate limiting rule
  rule {
    name     = "rate-limit"
    priority = 1

    action {
      block {}
    }

    statement {
      rate_based_statement {
        limit              = 2000
        aggregate_key_type = "IP"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "rate-limit"
      sampled_requests_enabled   = true
    }
  }

  # Geo-blocking rule (optional)
  rule {
    name     = "geo-block"
    priority = 2

    action {
      block {}
    }

    statement {
      geo_match_statement {
        country_codes = var.blocked_countries
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "geo-block"
      sampled_requests_enabled   = true
    }
  }

  # AWS Managed Rules
  rule {
    name     = "aws-managed-rules"
    priority = 3

    override_action {
      none {}
    }

    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesCommonRuleSet"
        vendor_name = "AWS"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "aws-managed-rules"
      sampled_requests_enabled   = true
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "validator-waf"
    sampled_requests_enabled   = true
  }

  tags = {
    Name = "validator-waf"
  }
}

# Associate WAF with ALB
resource "aws_wafv2_web_acl_association" "alb_waf" {
  resource_arn = aws_lb.validator_alb.arn
  web_acl_arn  = aws_wafv2_web_acl.validator_waf.arn
}

# Launch Template for Validators
resource "aws_launch_template" "validator" {
  name_prefix   = "validator-"
  image_id      = data.aws_ami.ubuntu.id
  instance_type = "c6i.2xlarge"

  vpc_security_group_ids = [aws_security_group.validator_sg.id]

  user_data = base64encode(templatefile("${path.module}/validator-init.sh", {
    validator_index = 0
  }))

  block_device_mappings {
    device_name = "/dev/sda1"

    ebs {
      volume_size           = 500
      volume_type           = "gp3"
      iops                  = 3000
      throughput            = 125
      delete_on_termination = true
      encrypted             = true
    }
  }

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  monitoring {
    enabled = true
  }

  tag_specifications {
    resource_type = "instance"

    tags = {
      Name = "validator"
    }
  }
}

# Auto Scaling Group for Validators
resource "aws_autoscaling_group" "validator_asg" {
  name                = "validator-asg"
  vpc_zone_identifier = aws_subnet.validator_subnet[*].id
  target_group_arns   = [aws_lb_target_group.validator_tg.arn]
  health_check_type   = "ELB"
  health_check_grace_period = 300

  min_size         = var.validator_count
  max_size         = var.validator_count * 2
  desired_capacity = var.validator_count

  launch_template {
    id      = aws_launch_template.validator.id
    version = "$Latest"
  }

  tag {
    key                 = "Name"
    value               = "validator"
    propagate_at_launch = true
  }
}

# CloudWatch Alarms for DDoS Detection
resource "aws_cloudwatch_metric_alarm" "high_network_in" {
  alarm_name          = "high-network-in"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "NetworkIn"
  namespace           = "AWS/EC2"
  period              = "300"
  statistic           = "Average"
  threshold           = "1000000000" # 1 GB
  alarm_description   = "This metric monitors high inbound network traffic"
  alarm_actions       = [aws_sns_topic.alerts.arn]

  dimensions = {
    AutoScalingGroupName = aws_autoscaling_group.validator_asg.name
  }
}

resource "aws_cloudwatch_metric_alarm" "high_request_count" {
  alarm_name          = "high-request-count"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "RequestCount"
  namespace           = "AWS/ApplicationELB"
  period              = "60"
  statistic           = "Sum"
  threshold           = "10000"
  alarm_description   = "This metric monitors high request count"
  alarm_actions       = [aws_sns_topic.alerts.arn]

  dimensions = {
    LoadBalancer = aws_lb.validator_alb.arn_suffix
  }
}

# SNS Topic for Alerts
resource "aws_sns_topic" "alerts" {
  name = "validator-alerts"
}

resource "aws_sns_topic_subscription" "alerts_email" {
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}

# Outputs
output "alb_dns_name" {
  value = aws_lb.validator_alb.dns_name
}

output "validator_subnet_ids" {
  value = aws_subnet.validator_subnet[*].id
}

output "waf_web_acl_id" {
  value = aws_wafv2_web_acl.validator_waf.id
}
