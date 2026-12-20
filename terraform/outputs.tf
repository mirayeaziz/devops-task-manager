output "vpc_id" {
  value = aws_vpc.main.id
}

output "public_subnet_ids" {
  value = aws_subnet.public[*].id
}

output "app_server_public_ip" {
  value = aws_instance.app.public_ip
}

output "app_url" {
  value = "http://${aws_instance.app.public_ip}"
}

output "ssh_command" {
  value = "ssh -i terraform/taskmanager-key.pem ubuntu@${aws_instance.app.public_ip}"
}

output "ansible_inventory_file" {
  value = local_file.ansible_inventory.filename
}
