# Runs the Ansible playbook against the AWS EC2 server (from WSL) so the output can be screenshotted.
Write-Host "Running Ansible: configure EC2 server + deploy Task Manager" -ForegroundColor Cyan
wsl -d Ubuntu -e bash -c "sed -i 's/\r$//' /mnt/d/devops-task-manager/scripts/ansible-run.sh; bash /mnt/d/devops-task-manager/scripts/ansible-run.sh"
$ip = (Get-Content D:\devops-task-manager\ansible\inventory\hosts.ini | Select-String 'ansible_host=(\S+)').Matches[0].Groups[1].Value
Write-Host "`n>>> Screenshot the PLAY RECAP above as fig13-ansible-run, then press Enter <<<" -ForegroundColor Yellow
Read-Host | Out-Null
Write-Host "Opening the live app on AWS: http://$ip" -ForegroundColor Green
Start-Process "http://$ip"
Write-Host ">>> Screenshot the browser as fig14-aws-live-app <<<" -ForegroundColor Yellow
