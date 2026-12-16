terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "us-west-2"
}

variable "my_ip" {
  description = "Your public IP, the only one allowed to SSH in"
  type        = string
}

variable "key_name" {
  description = "Name of your EC2 key pair"
  type        = string
}

resource "aws_security_group" "bus" {
  name = "bus-tracker"

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["${var.my_ip}/32"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "bus" {
  ami                    = "ami-07c8d811e6ed3823c" # Ubuntu 24.04, us-west-2
  instance_type          = "t3.micro"
  key_name               = var.key_name
  vpc_security_group_ids = [aws_security_group.bus.id]

  root_block_device {
    volume_size = 20
  }

  user_data = <<-EOT
    #!/bin/bash
    curl -fsSL https://get.docker.com | sh
    git clone https://github.com/Avarg116/UCLA-Bus-Reliability-Tracker.git /home/ubuntu/bus
    cd /home/ubuntu/bus
    docker compose up -d --build
    echo '0 10 * * * root curl -sf "https://uclabruinbus.tripshot.com/v1/gtfs.zip?regionId=CA558DDC-D7F2-4B48-9CAC-DEEA1134F820" -o /home/ubuntu/schedule-$(date +\%F).zip' > /etc/cron.d/schedule
  EOT
}

output "public_ip" {
  value = aws_instance.bus.public_ip
}
