# From: chapter7
# Language: hcl

# Terraform: Global load balancer with health checks

resource "aws_lb" "global" {
  name               = "bridge-global-lb"
  load_balancer_type = "application"
  subnets            = var.public_subnets
  
  enable_cross_zone_load_balancing = true
  enable_deletion_protection       = true
}

resource "aws_lb_target_group" "us_east" {
  name     = "bridge-us-east"
  port     = 443
  protocol = "HTTPS"
  vpc_id   = var.vpc_id
  
  health_check {
    enabled             = true
    healthy_threshold   = 2
    unhealthy_threshold = 3
    timeout             = 5
    interval            = 30
    path                = "/health"
    matcher             = "200"
  }
}

resource "aws_lb_target_group" "eu_west" {
  name     = "bridge-eu-west"
  port     = 443
  protocol = "HTTPS"
  vpc_id   = var.vpc_id
  
  health_check {
    enabled             = true
    healthy_threshold   = 2
    unhealthy_threshold = 3
    timeout             = 5
    interval            = 30
    path                = "/health"
    matcher             = "200"
  }
}

resource "aws_lb_listener" "https" {
  load_balancer_arn = aws_lb.global.arn
  port              = "443"
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS-1-2-2017-01"
  certificate_arn   = var.ssl_certificate_arn
  
  default_action {
    type = "forward"
    
    forward {
      target_group {
        arn    = aws_lb_target_group.us_east.arn
        weight = 100
      }
      
      target_group {
        arn    = aws_lb_target_group.eu_west.arn
        weight = 0  # Standby
      }
      
      stickiness {
        enabled  = true
        duration = 3600
      }
    }
  }
}

# CloudWatch alarm for automatic failover
resource "aws_cloudwatch_metric_alarm" "us_east_unhealthy" {
  alarm_name          = "us-east-unhealthy"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "UnHealthyHostCount"
  namespace           = "AWS/ApplicationELB"
  period              = "60"
  statistic           = "Average"
  threshold           = "2"
  alarm_description   = "US-East region unhealthy"
  alarm_actions       = [aws_sns_topic.failover.arn]
  
  dimensions = {
    TargetGroup  = aws_lb_target_group.us_east.arn_suffix
    LoadBalancer = aws_lb.global.arn_suffix
  }
}
